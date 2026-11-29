"""Weekly farmer messages (SMS + phone calls) from the command line or Windows Task Scheduler.

    python weekly_job.py            # preview only: shows what would be sent, sends nothing
    python weekly_job.py --send     # really send (Mondays from 06:00 Ghana time)
    python weekly_job.py --send --force   # send now, any day
"""

from __future__ import annotations

import argparse
import sys

from dotenv import load_dotenv

load_dotenv()

from modules.messaging import TwilioError, run_weekly  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Send this week's farm messages to registered farmers.")
    parser.add_argument("--send", action="store_true", help="Really send SMS and calls (otherwise preview only).")
    parser.add_argument("--force", action="store_true", help="Run even if it is not Monday morning.")
    args = parser.parse_args()
    try:
        result = run_weekly(send=args.send, force=args.force)
    except TwilioError as err:
        print(f"ERROR: {err}")
        return 1
    print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
