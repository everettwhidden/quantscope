import torch.nn as nn
import math 

def layer_macs(layer):
    if isinstance(layer, nn.Linear):
        return layer.in_features * layer.out_features

def layer_bytes_moved(layer, bits):
    if isinstance(layer, nn.Linear):
        return math.ceil(layer.in_features * layer.out_features) * bits/8 + 4*(layer.in_features + 2*layer.out_features + 1)

def layer_intensity(layer, bits):
    return layer_macs(layer) / layer_bytes_moved(layer, bits)

def bound(layer, bits, chip):
    ridge = chip["macs_per_s"] / chip["bytes_per_s"]
    if layer_intensity(layer, bits) < ridge:
        return "memory"
    return "compute"

def layer_energy(layer, bits, chip):
    return layer_macs(layer) * chip["pj_per_mac"] + layer_bytes_moved(layer, bits) * chip["pj_per_byte"]


    