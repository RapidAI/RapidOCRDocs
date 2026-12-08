---
title: RapidOCR 参数说明
description: RapidOCR 配置文件和检测、分类、识别模块参数说明。
comments: true
hide:
  - toc
---

## `config.yaml` 的生成

```bash linenums="1"
rapidocr config
```

## `default_rapidocr.yaml` 常用参数介绍

### Global

该部分为全局配置。

```yaml linenums="1"
Global:
    text_score: 0.5

    use_det: true
    use_cls: true
    use_rec: true

    use_preprocess_img: true
    min_side_len: 30
    max_side_len: 2000

    use_vertical_padding: true
    min_height: 30
    width_height_ratio: 8

    return_word_box: false
    return_single_char_box: false

    font_path: null
    log_level: "info" # debug / info / warning / error / critical

    model_root_dir: null
```

`text_score (float)`: 文本识别结果置信度，值越大，把握越大。取值范围：`[0, 1]`, 默认值是 0.5。

`use_det (bool)`: 是否使用文本检测。默认为 `True`。

`use_cls (bool)`: 是否使用文本行方向分类。默认为 `True`。

`use_rec (bool)`: 是否使用文本行识别。默认为 `True`。

> ⚠️注意：如果配置文件和调用时候同时声明 `use_det | use_cls | use_rec` 这三个参数，调用时参数会覆盖配置文件参数。

`use_preprocess_img (bool)`: 是否使用图像预处理。这里的预处理主要是 `min_hegiht` 和 `width_height_ratio` 两个参数控制是否对图像做补边操作。如果设置为 `False`，则 `min_hegiht` 和 `width_height_ratio` 参数均无效。默认为 `True`。

> 在 `rapidocr>=3.9.2` 中添加此参数。

`min_height (int)` : 图像最小高度（单位是像素），低于这个值时，会触发图像上下补边操作，补边会让文本检测模型更加准确检测到文本行。默认值为 30。

![](https://github.com/RapidAI/RapidOCR/releases/download/v1.1.0/single_line_text.jpg)

`width_height_ratio (float)`: 如果输入图像的宽高比大于 `width_height_ratio`，则会触发图像上下补边操作，取值为-1 时：不用这个参数. 默认值为 8。

`use_vertical_padding (bool)`: 是否对图像上下补边。该参数主要控制 `max_side_len` 和 `min_side_len` 两个参数是否生效。如果设置为 `False`，则这两个参数均无效。默认为 `True`。

> 在 `rapidocr>=3.9.2` 中添加此参数。

`max_side_len (int)`: 如果输入图像的最大边大于 `max_side_len`，则会按宽高比，将最大边缩放到 `max_side_len`。默认为 2000 px。

`min_side_len (int)`: 如果输入图像的最小边小于 `min_side_len`，则会按宽高比，将最小边缩放到 `min_side_len`。默认为 30 px。

`return_word_box (bool)`: 是否返回文字的单字坐标。默认为 `False`。

> 在 `rapidocr>=2.1.0` 中，纯中文、中英文混合返回单字坐标，纯英文返回单词坐标。
>
> 在 `rapidocr<=2.0.7` 中，纯中文、中英文混合和纯英文均返回单字坐标。
>
> 在 `rapidocr_onnxruntime>=1.4.1` 中，汉字返回单字坐标，英语返回单字母坐标。
>
> 在 `rapidocr_onnxruntime==1.4.0` 中，汉字会返回单字坐标，英语返回单词坐标。

`return_single_char_box (bool)`: 文本内容只有英文和数字情况下，是否返回单字坐标。默认为 `False`。

> 在 `rapidocr>=3.1.0` 中添加该参数，该参数只有在 `return_word_box=True` 时，才能生效。

```python
result = engine(img_url, return_word_box=True, return_single_char_box=True)
```

`font_path (str)`: 字体文件路径。如不提供，程序会自动下载预置的字体文件模型到本地。默认为 `None`。

`log_level (str)`: 日志级别设置。可选择的有 `debug / info / warning / error / critical`，默认为 `info`，会打印加载模型等日志。如果设置 `critical`，则不会打印任何日志。

> 在 `rapidocr>=3.4.0` 中添加此参数。

`model_root_dir (str)`: 指定预先下载的模型位置。默认为 `None`，保存到 `rapidocr` 安装目录的 `models` 下。

> 在 `rapidocr>=3.8.0` 中添加此参数。

### EngineConfig

!!! note

    下面显示的为最新版本配置。如果遇到某些字段未找到等问题。请切换为对应版本的当前文档查看。

该部分为相关推理引擎的配置文件，大家可按需配置。该部分后面可能会增删部分关键字，如果有需求，可以在文档下面评论区指出。

```yaml linenums="1"
EngineConfig:
    onnxruntime:
        intra_op_num_threads: -1
        inter_op_num_threads: -1
        enable_cpu_mem_arena: false

        cpu_ep_cfg:
            arena_extend_strategy: "kSameAsRequested"

        use_cuda: false
        cuda_ep_cfg:
            device_id: 0
            arena_extend_strategy: "kNextPowerOfTwo"
            cudnn_conv_algo_search: "EXHAUSTIVE"
            do_copy_in_default_stream: true

        use_dml: false
        dml_ep_cfg: null

        use_cann: false
        cann_ep_cfg:
            device_id: 0
            arena_extend_strategy: "kNextPowerOfTwo"
            npu_mem_limit:  21474836480 # 20 * 1024 * 1024 * 1024
            op_select_impl_mode: "high_performance"
            optypelist_for_implmode: "Gelu"
            enable_cann_graph: true

        # rapidocr >= 3.7.0
        use_coreml: false
        coreml_ep_cfg:
            ModelFormat: "MLProgram"
            MLComputeUnits: "ALL"
            RequireStaticInputShapes: 0
            EnableOnSubgraphs: 0
            SpecializationStrategy: "FastPrediction"
            ProfileComputePlan: 0
            AllowLowPrecisionAccumulationOnGPU: 0
            ModelCacheDirectory: "/tmp/RapidOCR"

    openvino:
        inference_num_threads: -1
        performance_hint: null
        performance_num_requests: -1
        enable_cpu_pinning: null
        num_streams: -1
        enable_hyper_threading: null
        scheduling_core_type: null
        inference_precision_hint: "f32"  # rapidocr>=3.10.1

    paddle:
        cpu_math_library_num_threads: -1

        use_npu: false
        npu_ep_cfg:
            device_id: 0
            envs:
                FLAGS_npu_jit_compile: 0
                FLAGS_use_stride_kernel: 0
                FLAGS_allocator_strategy: "auto_growth"
                CUSTOM_DEVICE_BLACK_LIST: "pad3d,pad3d_grad,set_value,set_value_with_tensor"
                FLAGS_npu_scale_aclnn: "True"
                FLAGS_npu_split_aclnn: "True"

        use_cuda: false
        cuda_ep_cfg:
            device_id: 0
            gpu_mem: 500

    torch:
        use_cuda: false
        cuda_ep_cfg:
            device_id: 0

        use_npu: false
        npu_ep_cfg:
            device_id: 0

    # rapidocr >= 3.7.0
    tensorrt:
        device_id: 0
        use_fp16: true
        use_int8: false
        workspace_size: 1073741824  # 1GB = 1 << 30

        cache_dir: null
        force_rebuild: false

        det_profile:
            min_shape: [1, 3, 32, 32]
            opt_shape: [1, 3, 736, 736]
            max_shape: [1, 3, 2048, 2048]

        rec_profile:
            min_shape: [1, 3, 48, 32]
            opt_shape: [6, 3, 48, 320]
            max_shape: [6, 3, 48, 2048]

        cls_profile:
            min_shape: [1, 3, 48, 32]
            opt_shape: [6, 3, 48, 192]
            max_shape: [6, 3, 48, 192]

    mnn: {}  # rapidocr>=3.6.0
```

以下按推理引擎逐项说明。`支持版本` 指该参数首次出现在默认配置 `config.yaml` 中的版本。

#### ONNX Runtime

##### Session 选项

| 参数 | 含义 | 默认值 | 支持版本 |
|------|------|--------|----------|
| `intra_op_num_threads` | `SessionOptions.intra_op_num_threads`，单个算子内部并行线程数。`-1` 表示由 ONNX Runtime 自动决定；手动设置时仅在 `1 ~ CPU 核心数` 范围内生效。| `-1` | `rapidocr>=0.0.3` |
| `inter_op_num_threads` | `SessionOptions.inter_op_num_threads`，不同算子之间的并行线程数。`-1` 表示自动决定；生效范围同上。| `-1` | `rapidocr>=0.0.3` |
| `enable_cpu_mem_arena` | `SessionOptions.enable_cpu_mem_arena`，是否启用 CPU 内存池复用。| `false` | `rapidocr>=3.0.0` |

##### CPU Execution Provider

| 参数 | 含义 | 默认值 | 支持版本 |
|------|------|--------|----------|
| `cpu_ep_cfg.arena_extend_strategy` | CPU EP 内存池扩展示略。| `"kSameAsRequested"` | `rapidocr>=3.1.0` |

##### CUDA Execution Provider

| 参数 | 含义 | 默认值 | 支持版本 |
|------|------|--------|----------|
| `use_cuda` | 是否尝试启用 CUDA EP；仅当安装 `onnxruntime-gpu` 且环境存在可用 GPU 时生效。| `false` | `rapidocr>=0.0.3` |
| `cuda_ep_cfg.device_id` | CUDA 设备 ID。| `0` | `rapidocr>=3.1.0` |
| `cuda_ep_cfg.arena_extend_strategy` | CUDA EP 显存池扩展示略。| `"kNextPowerOfTwo"` | `rapidocr>=3.1.0` |
| `cuda_ep_cfg.cudnn_conv_algo_search` | cuDNN 卷积算法搜索策略。| `"EXHAUSTIVE"` | `rapidocr>=3.1.0` |
| `cuda_ep_cfg.do_copy_in_default_stream` | 是否在默认 CUDA stream 上执行拷贝。| `true` | `rapidocr>=3.1.0` |

##### DirectML Execution Provider

| 参数 | 含义 | 默认值 | 支持版本 |
|------|------|--------|----------|
| `use_dml` | 是否尝试启用 DirectML EP；仅 Windows 10 Build 18362+ 且安装 `onnxruntime-directml` 时生效。| `false` | `rapidocr>=0.0.3` |
| `dml_ep_cfg` | DirectML EP 参数字典。`null` 时：若 CUDA 可用则复用 `cuda_ep_cfg`，否则复用 `cpu_ep_cfg`。| `null` | `rapidocr>=3.8.2` |

##### CANN Execution Provider

| 参数 | 含义 | 默认值 | 支持版本 |
|------|------|--------|----------|
| `use_cann` | 是否尝试启用 CANN EP；需安装带 CANN 支持的 ONNX Runtime 及昇腾软件栈。| `false` | `rapidocr>=3.1.0` |
| `cann_ep_cfg.device_id` | CANN 设备 ID。| `0` | `rapidocr>=3.1.0` |
| `cann_ep_cfg.arena_extend_strategy` | CANN EP 内存池扩展示略。| `"kNextPowerOfTwo"` | `rapidocr>=3.1.0` |
| `cann_ep_cfg.npu_mem_limit` | CANN EP 显存上限，单位字节（默认 20 GiB）。| `21474836480` | `rapidocr>=3.1.0` |
| `cann_ep_cfg.op_select_impl_mode` | 算子实现选择模式。| `"high_performance"` | `rapidocr>=3.1.0` |
| `cann_ep_cfg.optypelist_for_implmode` | 应用上述模式的算子白名单。| `"Gelu"` | `rapidocr>=3.1.0` |
| `cann_ep_cfg.enable_cann_graph` | 是否启用计算图模式。| `true` | `rapidocr>=3.1.0` |

##### CoreML Execution Provider

| 参数 | 含义 | 默认值 | 支持版本 |
|------|------|--------|----------|
| `use_coreml` | 是否尝试启用 CoreML EP；仅 macOS/iOS 且当前 ONNX Runtime 包含 `CoreMLExecutionProvider` 时生效。| `false` | `rapidocr>=3.7.0` |
| `coreml_ep_cfg.ModelFormat` | CoreML 模型格式。| `"MLProgram"` | `rapidocr>=3.7.0` |
| `coreml_ep_cfg.MLComputeUnits` | 计算单元选择。| `"ALL"` | `rapidocr>=3.7.0` |
| `coreml_ep_cfg.RequireStaticInputShapes` | 是否要求静态输入 Shape。| `0` | `rapidocr>=3.7.0` |
| `coreml_ep_cfg.EnableOnSubgraphs` | 是否在子图上启用 CoreML。| `0` | `rapidocr>=3.7.0` |
| `coreml_ep_cfg.SpecializationStrategy` | 模型特化策略。| `"FastPrediction"` | `rapidocr>=3.7.0` |
| `coreml_ep_cfg.ProfileComputePlan` | 是否输出计算计划性能分析。| `0` | `rapidocr>=3.7.0` |
| `coreml_ep_cfg.AllowLowPrecisionAccumulationOnGPU` | 是否允许 GPU 低精度累加。| `0` | `rapidocr>=3.7.0` |
| `coreml_ep_cfg.ModelCacheDirectory` | CoreML 模型缓存目录。| `"/tmp/RapidOCR"` | `rapidocr>=3.7.0` |

#### OpenVINO

| 参数 | 含义 | 默认值 | 支持版本 |
|------|------|--------|----------|
| `inference_num_threads` | CPU 推理线程数。`-1` 表示由 OpenVINO 自动决定；手动设置时仅在 `1 ~ CPU 核心数` 范围内生效。| `-1` | `rapidocr>=0.0.3` |
| `performance_hint` | 性能倾向提示，如 `"THROUGHPUT"`、`"LATENCY"`。`null` 表示不显式设置，使用 OpenVINO 默认策略。| `null` | `rapidocr>=3.3.0` |
| `performance_num_requests` | 性能提示对应的并行请求数。`-1` 表示自动。| `-1` | `rapidocr>=3.3.0` |
| `enable_cpu_pinning` | 是否将推理线程绑定到 CPU 核心。`null` 表示使用 OpenVINO 默认行为。| `null` | `rapidocr>=3.3.0` |
| `num_streams` | 推理流数量。`-1` 表示自动。| `-1` | `rapidocr>=3.3.0` |
| `enable_hyper_threading` | 是否使用超线程逻辑核心。`null` 表示使用 OpenVINO 默认行为。| `null` | `rapidocr>=3.3.0` |
| `scheduling_core_type` | CPU 核心调度类型，如 `"PCORE_ONLY"`、`"ECORE_ONLY"`。`null` 表示不限制。| `null` | `rapidocr>=3.3.0` |
| `inference_precision_hint` | CPU 推理精度提示，可选 `"f32"`、`"bf16"`、`"f16"`、`"undefined"`。显式设置会覆盖 OpenVINO 按硬件推导的精度；硬件不支持 `bf16/f16` 时仍可能回退。RapidOCR 默认固定为 `f32`，以保证不同 CPU 上输出一致；需要性能时可显式切到 `bf16/f16`。| `"f32"` | `rapidocr>=3.10.1` |

#### PaddlePaddle

| 参数 | 含义 | 默认值 | 支持版本 |
|------|------|--------|----------|
| `cpu_math_library_num_threads` | CPU 数学库线程数。`-1` 表示由 PaddlePaddle 自动决定；手动设置时仅在 `1 ~ CPU 核心数` 范围内生效。| `-1` | `rapidocr>=2.0.6` |
| `use_cuda` | 是否使用 GPU。需 PaddlePaddle 编译时启用 CUDA，且当前设备存在可用 GPU。| `false` | `rapidocr>=2.0.6` |
| `cuda_ep_cfg.device_id` | GPU 设备 ID。| `0` | `rapidocr>=3.4.3` |
| `cuda_ep_cfg.gpu_mem` | 初始显存池大小，单位 MB。| `500` | `rapidocr>=3.4.3` |
| `use_npu` | 是否使用 NPU 自定义设备。| `false` | `rapidocr>=3.3.0` |
| `npu_ep_cfg.device_id` | NPU 设备 ID。| `0` | `rapidocr>=3.4.3` |
| `npu_ep_cfg.envs.FLAGS_npu_jit_compile` | NPU JIT 编译开关。| `0` | `rapidocr>=3.5.0` |
| `npu_ep_cfg.envs.FLAGS_use_stride_kernel` | 是否启用 stride kernel。| `0` | `rapidocr>=3.5.0` |
| `npu_ep_cfg.envs.FLAGS_allocator_strategy` | 显存分配策略。| `"auto_growth"` | `rapidocr>=3.5.0` |
| `npu_ep_cfg.envs.CUSTOM_DEVICE_BLACK_LIST` | 禁用自定义设备实现的算子列表。| `"pad3d,pad3d_grad,set_value,set_value_with_tensor"` | `rapidocr>=3.5.0` |
| `npu_ep_cfg.envs.FLAGS_npu_scale_aclnn` | 是否启用 ACLNN 算子缩放。| `"True"` | `rapidocr>=3.5.0` |
| `npu_ep_cfg.envs.FLAGS_npu_split_aclnn` | 是否启用 ACLNN 算子拆分。| `"True"` | `rapidocr>=3.5.0` |

#### PyTorch

| 参数 | 含义 | 默认值 | 支持版本 |
|------|------|--------|----------|
| `use_cuda` | 是否使用 CUDA 设备。| `false` | `rapidocr>=0.0.3` |
| `cuda_ep_cfg.device_id` | CUDA 设备 ID，对应 `cuda:{device_id}`。| `0` | `rapidocr>=3.4.3` |
| `use_npu` | 是否使用 NPU 设备。| `false` | `rapidocr>=3.4.2` |
| `npu_ep_cfg.device_id` | NPU 设备 ID，对应 `npu:{device_id}`。| `0` | `rapidocr>=3.4.3` |
| `use_mps` | 是否使用 Apple MPS 设备（macOS）。| `false` | `rapidocr>=3.7.0` |

#### TensorRT

| 参数 | 含义 | 默认值 | 支持版本 |
|------|------|--------|----------|
| `device_id` | CUDA 设备 ID，构建 / 推理前通过 `cudaSetDevice` 设置。| `0` | `rapidocr>=3.7.0` |
| `use_fp16` | 是否启用 FP16 精度；仅在硬件支持时生效。优先级高于 `use_int8`。| `true` | `rapidocr>=3.7.0` |
| `use_int8` | 是否启用 INT8 精度；仅在硬件支持且 `use_fp16=false` 时生效。| `false` | `rapidocr>=3.7.0` |
| `workspace_size` | TensorRT 构建时的 workspace 上限，单位字节。| `1073741824`（1 GiB） | `rapidocr>=3.7.0` |
| `cache_dir` | 序列化 engine 的缓存目录。`null` 表示使用 `Global.model_root_dir/models`。| `null` | `rapidocr>=3.7.0` |
| `force_rebuild` | 是否忽略已有缓存强制重建 engine。| `false` | `rapidocr>=3.7.0` |
| `det_profile.min_shape` | 检测模型动态 Shape 下界，顺序为 NCHW。| `[1, 3, 32, 32]` | `rapidocr>=3.7.0` |
| `det_profile.opt_shape` | 检测模型动态 Shape 最优值，顺序为 NCHW。| `[1, 3, 736, 736]` | `rapidocr>=3.7.0` |
| `det_profile.max_shape` | 检测模型动态 Shape 上界，顺序为 NCHW。| `[1, 3, 2048, 2048]` | `rapidocr>=3.7.0` |
| `rec_profile.min_shape` | 识别模型动态 Shape 下界，顺序为 NCHW。| `[1, 3, 48, 32]` | `rapidocr>=3.7.0` |
| `rec_profile.opt_shape` | 识别模型动态 Shape 最优值，顺序为 NCHW。| `[6, 3, 48, 320]` | `rapidocr>=3.7.0` |
| `rec_profile.max_shape` | 识别模型动态 Shape 上界，顺序为 NCHW。| `[6, 3, 48, 2048]` | `rapidocr>=3.7.0` |
| `cls_profile.min_shape` | 分类模型动态 Shape 下界，顺序为 NCHW。| `[1, 3, 48, 32]` | `rapidocr>=3.7.0` |
| `cls_profile.opt_shape` | 分类模型动态 Shape 最优值，顺序为 NCHW。| `[6, 3, 48, 192]` | `rapidocr>=3.7.0` |
| `cls_profile.max_shape` | 分类模型动态 Shape 上界，顺序为 NCHW。| `[6, 3, 48, 192]` | `rapidocr>=3.7.0` |

#### MNN

| 参数 | 含义 | 默认值 | 支持版本 |
|------|------|--------|----------|
| `mnn` | MNN 引擎配置字典。当前版本无可配置项，保留为空字典即可。| `{}` | `rapidocr>=3.6.0` |

该部分的详细使用，请参见：[如何使用不同推理引擎？](./how_to_use_infer_engine.md)

各个推理引擎的 API：

- ONNX Runtime Python API 参见：[Python API](https://onnxruntime.ai/docs/api/python/api_summary.html)
- OpenVINO Python API 参见：[OpenVINO Python API](https://docs.openvino.ai/2025/api/ie_python_api/api.html)
- PaddlePaddle API 参见：[API 文档](https://www.paddlepaddle.org.cn/documentation/docs/zh/api/index_cn.html)
- PyTorch API 参见：[PyTorch documentation](https://docs.pytorch.org/docs/stable/index.html)
- MNN API 参见：[MNN](https://mnn-docs.readthedocs.io/en/latest/index.html)
- TensorRT API 参见：[TensorRT Python API](https://docs.nvidia.com/deeplearning/tensorrt/latest/_static/python-api/index.html)

以下三部分前 4 个参数基本类似，对应关系如下表，具体请参见 [模型列表](../../model_list.md) 文档：

| YAML 参数       | 对应枚举类       | 可用枚举值（示例）                 |导入方式 | 备注                                |
|-----------------|------------------|------------------|-------------------|-------------------------------------|
| `engine_type`   | `EngineType`     | `ONNXRUNTIME`（onnxruntime）<br/>`OPENVINO`（openvino）<br/>`PADDLE`（paddle）<br/>`TORCH`（torch）<br/>`MNN` (mnn)(`rapidocr>=3.6.0`)<br/>`TENSORRT`(tensorrt)(`rapidocr>=3.7.0`) | `from rapidocr import EngineType`|推理引擎类型         |
| `lang_type`     |  `LangDet`<br/> `LangCls`<br/> `LangRec` | `rapidocr<3.10.0`：使用对应枚举值。<br/>`rapidocr>=3.10.0`：除枚举外，也可直接传 `default_models.yaml` 中的语言编码字符串，例如 `"ch"`、`"japan"`、`"korean"`。|`from rapidocr import LangDet`<br/> `from rapidocr import LangCls` <br/>`from rapidocr import LangRec`| 根据 OCR 处理阶段、OCR 版本和模型类型解析模型路由；支持的编码以 [模型列表](../../model_list.md) 为准。|
| `model_type`    | `ModelType`      | `MOBILE`（mobile）<br/>`SERVER`（server）<br/>`TINY`(tiny) <br/> `SMALL`(small)<br/>`MEDIUM`(medium) |`from rapidocr import ModelType`| 模型大小与性能级别      |
| `ocr_version`   | `OCRVersion`     | `PPOCRV4`（PP-OCRv4）<br/>`PPOCRV5`（PP-OCRv5）<br/>`PPOCRV6`(PP-OCRv6) |`from rapidocr import OCRVersion`| 模型版本    |

### Det

```yaml linenums="1"
Det:
    engine_type: "onnxruntime"
    lang_type: "ch"
    model_type: "small"
    ocr_version: "PP-OCRv6"

    task_type: "det"

    model_path: null
    model_dir: null

    limit_side_len: 736
    limit_type: min
    std: [ 0.5, 0.5, 0.5 ]
    mean: [ 0.5, 0.5, 0.5 ]

    thresh: 0.3
    box_thresh: 0.5
    max_candidates: 1000
    unclip_ratio: 1.6
    use_dilation: true
    score_mode: fast
```

`engine_type (str)`: 选定推理引擎。支持 `onnxruntime`, `openvino`, `paddle` 和 `torch` 四个值。默认为 `onnxruntime`。

`lang_type (str)`: 支持检测的语种类型。具体可用编码由 OCR 版本和模型类型决定，详见 [模型列表](../../model_list.md)。默认为 `ch`。

> `rapidocr>=3.10.0` 支持直接传语言编码字符串，也兼容 `LangDet` 枚举。

`model_type (str)`: 模型量级选择，`PP-OCRv4` 和 `PP-OCRv5` 支持 `mobile`（轻量型）和 `server`（服务型）。`PP-OCRv6` 支持 `tiny`, `small` 和 `medium`，默认为 `PP-OCRv6` 的 `small`。

> 在 `rapidocr>=3.9.0` 中支持 `PP-OCRv6`。

`ocr_version (str)`: OCR 版本的选择，支持 `PP-OCRv4`、`PP-OCRv5` 和 `PP-OCRv6`，默认为 `PP-OCRv6`。

> 在 `rapidocr>=3.9.0` 中支持 `PP-OCRv6`。

`model_path (str)`: 文本检测模型路径，仅限于基于 PaddleOCR 训练所得 DBNet 文本检测模型。默认值为 `None`。

`model_dir (str)`: 模型存放路径或目录。如果是 PaddlePaddle，该参数则对应模型存在目录。其余推理引擎请使用 `model_path` 参数。

`limit_side_len (float)`: 限制图像边的长度的像素值。默认值为 736。

`limit_type (str)`: 限制图像的最小边长度还是最大边为 `limit_side_len`。示例解释：当 `limit_type=min` 和 `limit_side_len=736` 时，图像最小边小于 736 时，会将图像最小边拉伸到 736，另一边则按图像原始比例等比缩放。取值范围为：`[min, max]`，默认值为 `min`。

> 在 `rapidocr>=3.10.0` 中，修复了 `limit_type` 为 `max` 时不遵循 `limit_side_len` 约束的问题。

`thresh (float)`: 图像中文字部分和背景部分分割阈值。值越大，文字部分会越小。取值范围：`[0, 1]`，默认值为 0.3。

`box_thresh (float)`: 文本检测所得框是否保留的阈值，值越大，召回率越低。取值范围：`[0, 1]`，默认值为 0.5。

`max_candidates (int)`: 最大候选框数目。默认是 1000。

`unclip_ratio (float)`: 控制文本检测框的大小，值越大，检测框整体越大。取值范围：`[1.6, 2.0]`，默认值为 1.6。

`use_dilation (bool)`: 是否使用膨胀。默认为 `true`。该参数用于将检测到的文本区域做形态学的膨胀处理。

`score_mode (str)`: 计算文本框得分的方式。取值范围为：`[slow, fast]`，默认值为 `fast`。

### Cls

```yaml linenums="1"
Cls:
    engine_type: "onnxruntime"
    lang_type: "ch"
    model_type: "mobile"
    ocr_version: "PP-OCRv4"

    task_type: "cls"

    model_path: null
    model_dir: null

    cls_image_shape: [3, 48, 192]
    cls_batch_num: 6
    cls_thresh: 0.9
    label_list: ["0", "180"]
```

`engine_type (str)`: 同 Det 部分介绍。

`lang_type (str)`: 支持分类的语种类型。目前分类模型使用 `ch`/`multi` 路由，默认为 `ch`。

> 在 `rapidocr>=3.10.0` 可直接传语言编码字符串，也兼容 `LangCls` 枚举。

`model_type (str)`: 同 Det 部分介绍。

`ocr_version (str)`: 同 Det 部分介绍。

`model_path (str)`: 文本行方向分类模型路径，仅限于 PaddleOCR 训练所得二分类分类模型。默认值为 `None`。

`model_dir (str)`: 占位参数，暂时无效。

`cls_image_shape (List[int])`: 输入方向分类模型的图像 Shape(CHW)。默认值为 `[3, 48, 192]`。

`cls_batch_num (int)`: 批次推理的 batch 大小，一般采用默认值即可，太大并没有明显提速，效果还可能会差。默认值为 6。

`cls_thresh (float)`: 方向分类结果的置信度。取值范围：`[0, 1]`，默认值为 0.9。

`label_list (List[str])`: 方向分类的标签，0° 或者 180°，**该参数不能动**。默认值为 `["0", "180"]`。

### Rec

```yaml linenums="1"
Rec:
    engine_type: "onnxruntime"
    lang_type: "ch"
    model_type: "small"
    ocr_version: "PP-OCRv6"

    task_type: "rec"

    model_path: null
    model_dir: null

    rec_keys_path: null
    rec_img_shape: [3, 48, 320]
    rec_batch_num: 6
```

`engine_type (str)`: 同 Det 部分介绍。

`lang_type (str)`: 支持识别的语种类型。具体支持的语种参见 [模型列表](../../model_list.md)。

> 在 `rapidocr>=3.10.0` 可直接传语言编码字符串，也兼容 `LangRec` 枚举。

`model_type (str)`: 同 Det 部分介绍。

`ocr_version (str)`: 同 Det 部分介绍。

`model_path (str)`: 文本识别模型路径，仅限于 PaddleOCR 训练文本识别模型。默认值为 `None`。

`model_dir (str)`: 模型存放路径或目录。如果是 PaddlePaddle，该参数则对应模型存在目录。其余推理引擎请使用 `model_path` 参数。

`rec_keys_path (str)`: 文本识别模型对应的字典文件，默认为 `None`。

`rec_img_shape (List[int])`: 输入文本识别模型的图像 Shape(CHW)。默认值为 `[3, 48, 320]`。

`rec_batch_num (int)`: 批次推理的 batch 大小，一般采用默认值即可，太大并没有明显提速，效果还可能会差。默认值为 6。
