PYTHON := PYTHONDONTWRITEBYTECODE=1 python3 -B
SPEC_ASM := examples/spec_test.asm
VEC1_ASM := examples/vector_ror_case1.asm
VEC2_ASM := examples/vector_ror_case2.asm
VEC3_ASM := examples/vector_ror_case3.asm
TMP_BIN := /tmp/uvm_var26_tmp.bin
TMP_DUMP := /tmp/uvm_var26_tmp.json

.PHONY: all run test demo clean

all: test demo

run: demo

test:
	$(PYTHON) -m unittest discover -s tests -v

demo:
	$(PYTHON) -m src.cli $(SPEC_ASM) $(TMP_BIN) --test
	$(PYTHON) -m src.cli $(VEC1_ASM) $(TMP_BIN)
	$(PYTHON) -m src.interpreter_cli $(TMP_BIN) $(TMP_DUMP) 300:325
	@cat $(TMP_DUMP)
	$(PYTHON) -m src.cli $(VEC2_ASM) $(TMP_BIN)
	$(PYTHON) -m src.interpreter_cli $(TMP_BIN) $(TMP_DUMP) 300:325
	@cat $(TMP_DUMP)
	$(PYTHON) -m src.cli $(VEC3_ASM) $(TMP_BIN)
	$(PYTHON) -m src.interpreter_cli $(TMP_BIN) $(TMP_DUMP) 300:325
	@cat $(TMP_DUMP)
	@rm -f $(TMP_BIN) $(TMP_DUMP)

clean:
	find . -name "__pycache__" -type d -exec rm -rf {} +
	find . -name "*.pyc" -type f -delete
	rm -f $(TMP_BIN) $(TMP_DUMP)
