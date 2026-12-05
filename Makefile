PYTHON := PYTHONDONTWRITEBYTECODE=1 python3 -B
SPEC_ASM := examples/spec_test.asm
TMP_BIN := /tmp/uvm_var26_stage1.bin

.PHONY: all run test demo clean

all: test demo

run: demo

test:
	$(PYTHON) -m unittest discover -s tests -v

demo:
	$(PYTHON) -m src.cli $(SPEC_ASM) $(TMP_BIN) --test
	@rm -f $(TMP_BIN)

clean:
	find . -name "__pycache__" -type d -exec rm -rf {} +
	find . -name "*.pyc" -type f -delete
	rm -f $(TMP_BIN)
