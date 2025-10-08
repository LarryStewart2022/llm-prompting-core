from typing import List
import math

def accuracy(y_true: List[int], y_pred: List[int]) -> float:
    if not y_true:
        return 0.0
    return sum(int(a==b) for a,b in zip(y_true,y_pred)) / len(y_true)

def variance(values: List[float]) -> float:
    if len(values) <= 1:
        return 0.0
    m = sum(values)/len(values)
    return sum((v-m)**2 for v in values)/(len(values)-1)

def ece(confidences: List[float], correctness: List[int], num_bins: int = 10) -> float:
    # simple ECE estimator
    if not confidences:
        return 0.0
    bins = [ (i/num_bins, (i+1)/num_bins) for i in range(num_bins) ]
    total = 0.0
    n = len(confidences)
    for lo, hi in bins:
        idx = [i for i,c in enumerate(confidences) if (c>lo and c<=hi) or (lo==0 and c==0)]
        if not idx:
            continue
        acc = sum(correctness[i] for i in idx)/len(idx)
        conf = sum(confidences[i] for i in idx)/len(idx)
        total += (len(idx)/n) * abs(acc-conf)
    return total

def ci_wilson(p: float, n: int, z: float = 1.96):
    if n == 0:
        return (0.0, 0.0)
    denom = 1 + z*z/n
    center = (p + z*z/(2*n)) / denom
    margin = z*math.sqrt((p*(1-p) + z*z/(4*n))/n) / denom
    return (max(0.0, center - margin), min(1.0, center + margin))

