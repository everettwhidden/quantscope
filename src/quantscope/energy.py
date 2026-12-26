import torch.nn as nn
import math 

def layer_macs(layer):
    if isinstance(layer, nn.Linear):
        return layer.in_features * layer.out_features

def layer_bytes_moved(layer, bits):
    if isinstance(layer, nn.Linear):
        return math.ceil(layer.in_features * layer.out_features * bits/8) + 4*(layer.in_features + 2*layer.out_features + 1)

def layer_intensity(layer, bits):
    return layer_macs(layer) / layer_bytes_moved(layer, bits)

def bound(layer, bits, chip):
    ridge = chip["macs_per_s"] / chip["bytes_per_s"]
    if layer_intensity(layer, bits) < ridge:
        return "memory"
    return "compute"

# v0 : only weeights are quantized, MACs stay fp32
def layer_energy(layer, bits, chip):
    pj_per_mac = chip["pj_per_mac_fp32"] 
    mac_pj = layer_macs(layer) * pj_per_mac 
    bytes_pj = layer_bytes_moved(layer, bits) * chip["pj_per_byte"]
    return (mac_pj * 1e-12, bytes_pj * 1e-12) # picojoules to joules

def layer_time(layer, bits, chip):
    macs = layer_macs(layer) 
    n_bytes = layer_bytes_moved(layer, bits)
    math_speed = chip["macs_per_s"]
    mem_speed = chip["bytes_per_s"]
    math_time = macs / math_speed
    mem_time = n_bytes / mem_speed
    return max(mem_time, math_time)



    