.PHONY: test install-claude install-dsh pack

test:
	sh skills/mingli-xuanxue/scripts/verify.sh

install-claude:
	python3 install.py --platform claude --force

install-dsh:
	python3 install.py --platform dsh --force

pack:
	python3 skills/mingli-xuanxue/scripts/pack.py --out dist/mingli-xuanxue.zip
