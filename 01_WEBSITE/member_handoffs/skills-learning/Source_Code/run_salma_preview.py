import argparse
from salma_web import create_preview_app
from salma_web.runtime_modes import external_from_file, external_example_gap, demo_gap

if __name__ == '__main__':
    p = argparse.ArgumentParser(description='NEXORA Salma independent local preview')
    p.add_argument('--mode', choices=['mock','demo','external','operational'],default='mock')
    p.add_argument('--resume-id', help='Exact approved research snapshot ID for local operational mode')
    p.add_argument('--external-input')
    p.add_argument('--job-profiles')
    p.add_argument('--external-example',action='store_true')
    args = p.parse_args()
    provider = None
    if args.mode != 'operational' and args.resume_id is not None:
        p.error('--resume-id requires --mode operational')
    if args.mode == 'operational':
        if args.resume_id is None or args.external_input or args.external_example or args.job_profiles:
            p.error('Operational mode requires --resume-id and does not accept external options')
        from salma_web.operational_provider import OperationalProvider
        try:
            provider = OperationalProvider().bind(args.resume_id)
        except (OSError, ValueError, KeyError) as exc:
            p.error(f'Operational startup rejected: {exc}')
    elif args.mode == 'external':
        if bool(args.external_input) == args.external_example:
            p.error('Choose exactly one of --external-input or --external-example')
        if args.external_example and args.job_profiles:
            p.error('--job-profiles is for --external-input only')
        gap = external_example_gap() if args.external_example else external_from_file(args.external_input,args.job_profiles)
        provider = lambda: gap
    elif args.external_input or args.external_example or args.job_profiles:
        p.error('External input options require --mode external')
    elif args.mode == 'demo':
        gap = demo_gap()
        provider = lambda: gap
    create_preview_app(provider, args.mode).run(host='127.0.0.1',port=5056,debug=False)
