import sys
if "--check" in sys.argv:
    from .core.services import check
    check()
elif "--list" in sys.argv:
    from .core.scanner import scan_all
    for p in scan_all():
        print(p.source, p.category, p.rating, p.name, sep="\t")
else:
    from .ui.app import main
    sys.exit(main())
