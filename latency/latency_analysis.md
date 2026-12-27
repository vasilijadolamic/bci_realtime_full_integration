## Latency Analysis

### Per sample

| Step | First call | Steady state |
| Pull sample from LSL | ~25 ms | ~0.04 ms |
| Quasi-causal filtering | ~0.05 ms | ~0.007 ms |

The first pull takes about 25 ms (stream connection). After that, pulling and filtering cost well under 0.1 ms per sample, which is negligible next to the 4 ms sample period at 250 Hz.

The timestamps show that the gap between consecutive pulls shrinks from about 80 ms to about 1 ms. This suggests the loop was working through samples that had queued up in the LSL buffer during start-up. The pull time therefore measures the cost of the call, not the wait for new data.

### Per trial

| Step | First trial | Steady state |
| Pull | ~500 ms | ~15 ms |
| Filtering | ~75 ms | ~25 ms |
| Windowing | ~0.8 ms | ~0.5 ms |
| Feature extraction | ~3.2 ms | ~0.4 ms |
| Classifier | ~ 2 ms | ~0.3 ms |
| Feedback | ~1.0 ms | ~0.6 ms |
| **Total** | **584 ms** | **44 ms** |

- **The first trial is much slower**, because of the LSL connection, the buffer of the quasi-causal filter filling, and the initialising of the sliding window. Later trials are representative of normal operation.
- **Filtering dominates the total**. Per trial, the filter waits for enough new samples to arrive, so it reflects the stream rate and window step, not computing cost.
- **Our own processing is fast.** Filtering, windowing, feature extraction, classification and feedback together take about 26 ms per trial after the start-up trial. Overall, the system starts with high latencies, because of the filling of the buffer, but with time we can see that the overall performance of the system is considerably faster and it should be fast enough for the user to adapt to the system. Aproximately 44 ms could be considered negligable to human perseption.

### Visualisation

For the final loggers we turned the visualisation off (therefore you cannot see it in the loggers), because it adds a lot of latency. Based on previous runs we observed:

- **EEG plot:** the plot initialisation is fast (~0.5ms), and it displays flat lines until the buffer is full. The first full redraw has a large latency spike (~2000 ms), and later redraws take about 40 ms each.
- **Feature plot:** initialisation takes about ~300 ms, and each update after that takes about 30 ms.

### Loggers

The way we log the delays is by writing to a csv file each time we want to add a latency. Overall that is somewhat computationally expensive and might add additional delay to the system when in use. However our analysis does not acount for that as we take the delays as the system is running and not after we write to the csv files themselves.