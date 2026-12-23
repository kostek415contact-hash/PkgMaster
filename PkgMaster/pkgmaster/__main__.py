import sys
if "--check" in sys.argv:
    from .services import check
    check()
elif "--list" in sys.argv:
    from .scanner import scan_all
    for p in scan_all():
        print(p.source, p.category, p.rating, p.name, sep="\t")
else:
    from .gui import main
    sys.exit(main())
