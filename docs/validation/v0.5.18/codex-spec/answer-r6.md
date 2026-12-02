FIX_REQUIRED

1. `HEAD` matched `0e099858` and was on `main`. The night-launch guard, NR-R5 gap handling, S1 variance and unresolved flags landed. The geometry pin still has the gap below (`runlog18.py:401–403`, `nrr5.py:212,348–375,394`, `sim18.py:172–187,398–420`, `d1-record.md:105–107`).

2. The pin passes for the current file and rejects a wrong receipt. It also accepted an eager default on `cell_quadratic` that would change `M` at import time (`runlog18.py:253–286`, `test_v0518_d1_tools.py:385–392`). Replace `runlog18.py:261–262` with these two lines at the existing indentation:  
   `if node.decorator_list or getattr(node, "type_params", []) or any(d is not None and not isinstance(d, ast.Constant) for d in (*node.args.defaults, *node.args.kw_defaults)):`  
   `    raise ValueError(f"{node.name} must be undecorated, have no type parameters, and use only literal defaults")`

3. Yes. `cell_quadratic` applies the lifted covariance column by column. The test checks a nonzero S1 correction against the stored contrast covariance. I ran the test body read-only and independently verified three columns against a dense covariance calculation (`sim18.py:172–202`, `test_v0518_d1_tools.py:225–239`).

