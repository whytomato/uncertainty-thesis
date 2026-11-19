"""Replay retained real failure probes after the research services have been started.

Writes new replay evidence, preserving the original files and model hashes.
This script never starts services. The provider-truncation case is a characterization
of the recorded 250-token request and fails if the provider behavior has changed.
"""
import argparse
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit

OUT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(OUT/'tools'))
from http_evidence import Evidence

CASES = {
    'missing_diagnostic_model': ('evidence/smartfix/fixed-failure-events.json',0,503),
    'missing_safety_model': ('evidence/smartfix/fixed-failure-events.json',2,503),
    'provider_truncation': ('evidence/smartfix/truncation-baseline-events.json',0,200),
}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case',choices=CASES,required=True)
    args=parser.parse_args()
    source,index,expected_status=CASES[args.case]
    request=json.loads((OUT/source).read_text())[index]
    endpoint=urlsplit(request['url'])
    assert endpoint.hostname in {'localhost','127.0.0.1'}
    assert endpoint.port in {45707,45703,11435}
    evidence=Evidence(OUT/'evidence/smartfix'/('replay-'+args.case+'-events.json'))
    status,response=evidence.request(request['method'],request['url'],request['request'])
    assert status==expected_status,(status,response)
    if args.case=='provider_truncation':
        assert response['done_reason']=='length',response
    evidence.verified('replay_'+args.case,original_source=source,original_pointer='/'+str(index))


if __name__=='__main__':
    main()
