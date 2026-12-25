# rough placeholder specs, replace with sourced numbers later
# energy values: Horowitz ISSCC 2014, 45 nm estimates
CHIPS = {
    "gpu_example": {
        "macs_per_s": 1e14,
        "bytes_per_s": 2e12,
        "pj_per_mac_int8": 0.23,
        "pj_per_mac_fp32": 4.6,
        "pj_per_byte": 2.5,
    },
    "mcu_example": {
        "macs_per_s": 2.4e8,
        "bytes_per_s": 4.8e8,
        "pj_per_mac_int8": 0.23,
        "pj_per_mac_fp32": 4.6,
        "pj_per_byte": 2.5,
    },
}