"""Verify per-event traces from the VST3 ABI host after an 88emu core update."""
import argparse
import collections
import json
import os
from pathlib import Path
import re
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--host', type=Path, required=True)
parser.add_argument('--plugin', type=Path, required=True)
parser.add_argument('--fixtures', type=Path, required=True)
parser.add_argument('--log', type=Path, required=True)
parser.add_argument('--report', type=Path, required=True)
args = parser.parse_args()
args.report.mkdir(parents=True, exist_ok=True)
results = {}
for name, fixture, mode in [('melt_standard', 'melt.txt', 'standard'), ('melt_raw', 'melt.txt', 'raw'),
                             ('four_both', 'four.txt', 'both'), ('four_multipoint', 'four.txt', 'multipoint'),
                             ('controls_detached', 'controls.txt', 'detached')]:
    path = args.fixtures / fixture
    expected = collections.Counter(tuple(line.split()) for line in path.read_text().splitlines())
    if mode == 'multipoint':
        for (port, data), n in list(expected.items()):
            if data.startswith('c'):
                expected[port, data[:2] + f'{(int(data[2:4], 16) + 1) % 128:02x}'] += n
    start = args.log.stat().st_size if args.log.exists() else 0
    environment = dict(os.environ, EMU88_TEST_TRACE_MARKERS=str(args.log.resolve()))
    run = subprocess.run([str(args.host.resolve()), str(args.plugin.resolve()), str(path.resolve()), mode],
                         env=environment, capture_output=True, text=True)
    (args.report / f'{name}.txt').write_text(run.stdout + run.stderr)
    run.check_returncode()
    with args.log.open('rb') as stream:
        stream.seek(start)
        trace = stream.read().decode()
    (args.report / f'{name}.log').write_text(trace)
    segment = trace.split('TEST_FIXTURE_BEGIN', 1)[1].split('TEST_FIXTURE_END', 1)[0]
    actual = collections.Counter()
    for port, short, sysex in re.findall(r'DELIVER source=3 port=(\d+) offset=\d+ midi=([0-9a-f,]+) sysex=([^\r\n]*)', segment):
        values = short.split(',')
        payload = sysex.replace(' ', '') if sysex else ''.join(values[:2] if values[0][0] in ('c', 'd') else values)
        actual[port, payload] += 1
    assert actual == expected, f'{name}: missing={expected - actual}, extra={actual - expected}'
    if mode == 'detached':
        assert 'controllerLinked=0' in segment
    if mode == 'multipoint':
        assert len(re.findall(r'DELIVER source=3 port=\d+ offset=128 midi=c', segment)) == 64
    results[name] = {'received': sum(actual.values()), 'bytes_and_ports_match': True}
    print('PASS', name, results[name], flush=True)
(args.report / 'results.json').write_text(json.dumps(results, indent=2))
