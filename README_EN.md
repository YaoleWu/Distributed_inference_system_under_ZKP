# Verifiable distributed inference

[简体中文](README.md) · [Recorded timings](metrics/advanced_experiments.json) · [Design notes in Chinese](PROJECT_PLAN.md)

My undergraduate project explores the cost of checking a neural network one slice at a time. PyTorch exports the slices to ONNX. Each worker runs its slice and can produce an EZKL proof. A coordinator passes the activations to the next worker and checks the handoff.

![Two workers return activations and proof data to a coordinator.](docs/pipeline.svg)

The [two-layer demo](models/full_model.py) maps five input values to four activations and then three outputs. The timing experiment uses a separate [eight-layer model](models/configurable_model.py).

## Read the measurements

Run `python scripts/summarize_results.py` from the repository root. The script only needs the standard library. It reads the [recorded P1 runs](metrics/advanced_experiments.json) without launching workers or generating proofs.

| Proofs | Latency | Reduction |
| --- | ---: | ---: |
| 8/8 | 12,139.24 ms | Baseline |
| 4/8 | 6,264.66 ms | 48.39% |
| 2/8 | 3,760.52 ms | 69.02% |

The baseline covers all eight slices. In row order, proof generation took 11,447.86 ms, 5,801.53 ms and 3,638.14 ms.

These are single requests after worker startup, one normal run per configuration. The faster runs cover fewer slices with proofs. Compare actual counts as well as target ratios. In the four-slice experiment both 25% and 50% selected the first and last slices.

## Run the two-worker demo

The original environment used Windows, Miniconda and Python 3.13. Start in a fresh checkout. The first run may download EZKL parameters and the scripts overwrite local model and metrics files.

```powershell
conda create -n zkp-demo python=3.13 -y
conda activate zkp-demo
python -m pip install -r requirements.txt
python scripts/run_single_machine_demo.py
python scripts/run_stage2.py
```

The first script exports the model slices. The second starts workers on localhost ports 8001 and 8002. Inspect [the stage two output](metrics/stage2_latest.json) after the run. The checked-in example used fault injection, while the command above runs the normal path.

See the [coordinator](distributed/master.py), [worker](distributed/worker.py), [experiment driver](scripts/run_advanced_experiments.py) and [visibility measurements](metrics/p2_visibility_modes.json).
