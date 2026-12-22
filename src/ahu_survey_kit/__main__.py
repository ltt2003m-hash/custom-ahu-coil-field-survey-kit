"""支持 `python -m ahu_survey_kit` 直接执行。"""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
