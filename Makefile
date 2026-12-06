PYTHON := PYTHONDONTWRITEBYTECODE=1 python3 -B
SPEC_ASM := examples/spec_test.asm
COPY_ASM := examples/array_copy.asm
TMP_SPEC_BIN := /tmp/uvm_var26_spec.bin
TMP_COPY_BIN := /tmp/uvm_var26_copy.bin
TMP_DUMP_JSON := /tmp/uvm_var26_dump.json

.PHONY: all run test demo clean

all: test demo

run: demo

test:
	$(PYTHON) -m unittest discover -s tests -v

demo:
	$(PYTHON) -m src.cli $(SPEC_ASM) $(TMP_SPEC_BIN) --test
	$(PYTHON) -m src.cli $(COPY_ASM) $(TMP_COPY_BIN)
	$(PYTHON) -m src.interpreter_cli $(TMP_COPY_BIN) $(TMP_DUMP_JSON) 100:114
	@cat $(TMP_DUMP_JSON)
	@rm -f $(TMP_SPEC_BIN) $(TMP_COPY_BIN) $(TMP_DUMP_JSON)

clean:
	find . -name "__pycache__" -type d -exec rm -rf {} +
	find . -name "*.pyc" -type f -delete
	rm -f $(TMP_SPEC_BIN) $(TMP_COPY_BIN) $(TMP_DUMP_JSON)
