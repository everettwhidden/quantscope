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
    
    # original ESP32 (Xtensa LX6), 240 MHz, one core
    "esp32": {
        # 240 MHz / 4.1 cycles per fp32 MAC, includes load time
        # ESP-DSP benchmarks, dsps_dotprod_f32, N=256, 1047 cycles
        # https://docs.espressif.com/projects/esp-dsp/en/latest/esp32/esp-dsp-benchmarks.html
        "macs_per_s": 5.9e7,

        # same benchmark: 2 floats (8 bytes) loaded per MAC
        # lower bound
        "bytes_per_s": 4.7e8,

        # Horowitz ISSCC 2014, 45 nm estimates, not measured on an ESP32
        "pj_per_mac_int8": 0.23,
        "pj_per_mac_fp32": 4.6,
        "pj_per_byte": 2.5,
    },

    # NVIDIA H100 SXM, peak specs
    "h100": {
        # 67 FP32 TFLOPS / 2 FLOPs per MAC
        # https://www.nvidia.com/en-us/data-center/h100/
        "macs_per_s": 3.35e13,
        "bytes_per_s": 3.35e12,  # same page, 3.35 TB/s

        # Horowitz ISSCC 2014, 45 nm, H100 is a much newer process
        "pj_per_mac_int8": 0.23,
        "pj_per_mac_fp32": 4.6,

        # 3.9 pJ/bit * 8, HBM2 (H100 uses HBM3), O'Connor et al. MICRO 2017
        # https://doi.org/10.1145/3123939.3124545
        "pj_per_byte": 31.2,
    },
}