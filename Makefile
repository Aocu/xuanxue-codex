.PHONY: test install-claude install-dsh pack

test:
	sh scripts/verify.sh

install-claude:
	python3 install.py --platform claude --force

install-dsh:
	python3 install.py --platform dsh --force

pack:
	python3 scripts/pack.py --out dist/xuanxue-codex.zip
