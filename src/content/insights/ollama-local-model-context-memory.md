---
title: "Running Ollama Locally: Model Size, Context Length and Memory Troubleshooting"
description: "Diagnose Ollama memory usage, choose model quantization and context, inspect CPU/GPU offloading, and run a controlled local memory experiment."
summary: "Model file size is not runtime memory. Separate stored weights, KV cache and runtime overhead; verify actual context and CPU/GPU placement with a reproducible local measurement protocol. Numerical examples are theoretical, not hardware benchmarks."
category: "AI Automation & Engineering"
datePublished: 2026-12-13
dateModified: 2026-12-13
keywords:
  - "Ollama local LLM"
  - "Ollama memory troubleshooting"
  - "Ollama context length"
  - "KV cache"
  - "LLM quantization"
  - "GPU offloading"
image: "/images/ollama-local-memory.svg"
imageAlt: "Schematic memory budget: stored weights, KV cache and runtime buffers; not a measured allocation."
draft: false
sources:
  - title: "Ollama — Context length"
    url: "https://docs.ollama.com/context-length"
  - title: "Ollama — FAQ"
    url: "https://docs.ollama.com/faq"
  - title: "Ollama — Generate API"
    url: "https://docs.ollama.com/api/generate"
  - title: "Ollama — List running models"
    url: "https://docs.ollama.com/api/ps"
  - title: "Ollama — Troubleshooting"
    url: "https://docs.ollama.com/troubleshooting"
  - title: "Ollama library — llama3.2:1b"
    url: "https://ollama.com/library/llama3.2:1b"
---

## Why does a small downloaded model need more memory?

The model file represents stored parameters and metadata, not the complete runtime memory budget. At inference time, the engine must also maintain attention state and temporary buffers. Context length, concurrency, the backend, available system RAM and VRAM determine whether the model fits and where it runs. The first step is to measure the loaded model rather than guess from the download size.

<img src="/images/ollama-local-memory.svg" alt="Schematic memory budget: stored weights, KV cache and runtime buffers; not a measured allocation." width="1600" height="900" loading="lazy">

## 1. Estimate weights, not total memory

For N parameters represented using b bits per weight, the ideal packed weight storage is N × b / 8 bytes. For a hypothetical seven-billion-parameter model:

| Weight precision | Ideal storage (decimal GB) |
| --- | ---: |
| 16 bit | 14 |
| 8 bit | 7 |
| 4 bit | 3.5 |

These are arithmetic examples, not Ollama measurements. Real GGUF files have tensor-specific precision, block quantization metadata and other structures. A quantized file may be larger than the ideal estimate. A model's name or parameter count does not guarantee its exact quantization. Inspect the locally installed tag and its details. More aggressive quantization may reduce memory, but it can also reduce quality; test on the target task rather than selecting purely by size.

## 2. Context length and KV cache

Context is the token budget available to the model, including input, conversation history or retrieved passages and generated continuation. Tokens are not words, and token counts differ between models and languages. A large context setting does not improve every task; it consumes memory and must fit the supported model limit. Trim irrelevant history or retrieve only useful chunks before increasing the window.

For a conventional decoder-only transformer with a dense KV cache, an illustrative uncompressed cache estimate per sequence is:

KV bytes ≈ 2 × L × Hkv × d × T × s

L is the number of attention layers, Hkv the number of key/value heads, d the head dimension, T cached tokens, and s bytes per cache element. The factor 2 represents keys and values. With a hypothetical 32-layer model, 8 KV heads, head dimension 128 and FP16 cache (2 bytes), 4096 tokens give 512 MiB, 8192 give 1 GiB and 16384 give 2 GiB. Parallel sequences can increase the budget further. These are illustrative architecture calculations, not characteristics of the example 1B model; allocation, sliding windows, mixed attention, backend and cache quantization can change actual usage.

## 3. Observe CPU and GPU placement

Install Ollama from its official distribution and use a local, non-cloud model. The following PowerShell commands intentionally download a small model if it is absent; the tag may change, so record the actual digest and version.

```powershell
ollama --version
ollama pull llama3.2:1b
ollama list
ollama show llama3.2:1b
ollama ps
```

Use an idle machine or isolated test instance. Do not stop a model serving someone else's request. The PROCESSOR field in ollama ps shows whether the loaded model is on CPU, GPU or split between them. CPU-only inference is not necessarily a failure, but it may be slower. Model runtime SIZE and API size_vram are engine-reported loaded-model values; they are not the peak process RAM or total system VRAM. On unified-memory devices the pools are not independent. Observe operating-system memory and the supported GPU monitor separately.

Current official documentation describes hardware-dependent context defaults, while the FAQ also contains a 4096-token default example. This is a reason to set num_ctx explicitly and read back context_length instead of assuming a universal default.

## 4. A controlled local experiment

The goal is to compare allocated context at 2048, 4096 and 8192 tokens while holding the model, prompt, output cap and concurrency constant. Use a disposable local instance with no other workload; configure one parallel request before starting the dedicated server if necessary, using the official platform-specific instructions. Do not change global settings on a shared installation. The same synthetic prompt is deliberately short; the experiment measures the effect of the configured context, not long-prompt accuracy or maximum throughput.

Run these commands only against the dedicated local Ollama server at `127.0.0.1:11434`; ensure the CLI uses that same server (check `OLLAMA_HOST`). The cleanup uses the same API endpoint with `keep_alive: 0`.

```powershell
$ErrorActionPreference = 'Stop'
$model = 'llama3.2:1b'
$base = 'http://127.0.0.1:11434'
$prompt = 'Return three numbered tips for organizing a fictional reading list.'
foreach ($ctx in @(2048, 4096, 8192)) {
    # Dedicated test instance only: do not unload a shared service's model.
    $running = Invoke-RestMethod "$base/api/ps"
    if (@($running.models | Where-Object { $_ -ne $null }).Count -gt 0) {
        throw 'Test instance must start with no loaded models.'
    }
    $body = @{ model = $model; prompt = $prompt; stream = $false;
        keep_alive = '5m'; options = @{ num_ctx = $ctx; num_predict = 64;
            temperature = 0; seed = 42 } } | ConvertTo-Json -Depth 5
    try {
        $r = Invoke-RestMethod -Uri "$base/api/generate" -Method Post `
            -ContentType 'application/json' -Body $body -TimeoutSec 300
        $ps = Invoke-RestMethod "$base/api/ps"
        $loaded = @($ps.models | Where-Object { $_.name -eq $model })
        if ($loaded.Count -ne 1 -or $r.done -ne $true) {
            throw 'Generation or loaded-model verification failed.'
        }
        $m = $loaded[0]
        $tokPerSec = if ($r.eval_duration -gt 0) {
            [math]::Round($r.eval_count * 1e9 / $r.eval_duration, 2)
        } else { $null }
        [pscustomobject]@{
            requested_ctx = $ctx; actual_ctx = $m.context_length
            digest = $m.digest; loaded_bytes = $m.size; vram_bytes = $m.size_vram
            prompt_tokens = $r.prompt_eval_count; output_tokens = $r.eval_count
            done_reason = $r.done_reason; load_ns = $r.load_duration
            total_ns = $r.total_duration; decode_tokens_per_sec = $tokPerSec
        } | ConvertTo-Json -Compress
        ollama ps
        if ($LASTEXITCODE -ne 0) { throw 'ollama ps failed.' }
    } finally {
        $unload = @{ model = $model; prompt = ''; stream = $false;
            keep_alive = 0 } | ConvertTo-Json
        Invoke-RestMethod -Uri "$base/api/generate" -Method Post `
            -ContentType 'application/json' -Body $unload -TimeoutSec 60 | Out-Null
    }
}
```

Run each condition separately and stop on the first failure. Record the Ollama version, OS, CPU, GPU, available RAM/VRAM, model digest, quantization, backend, concurrency and actual context length. If the returned context differs from the requested value, report the actual value and investigate clamping rather than treating the comparison as valid. If a field is absent, mark it unavailable. While generating, independently monitor process and GPU memory, including baseline and peak; the API snapshot alone cannot establish peak memory. Repeat each successful condition three times if making timing comparisons, with an unloaded model before each run, and report median and range. A cold-load test is not a warm-generation benchmark.

| Requested context | Actual context | Loaded bytes | VRAM bytes | Decode tokens/s | Peak RAM/VRAM |
| --- | --- | --- | --- | --- | --- |
| 2048 | measure | measure | measure | measure | measure |
| 4096 | measure | measure | measure | measure | measure |
| 8192 | measure | measure | measure | measure | measure |

The generation response's eval_duration is in nanoseconds; output throughput is eval_count × 10^9 / eval_duration when the denominator is positive. Keep total_duration and load_duration separate. A bounded output may stop because of the limit; check done_reason. This protocol was prepared from official API documentation; no Ollama runtime or target hardware was available for an actual inference benchmark in the drafting environment. No example output is presented as measured data.

## 5. Diagnose symptoms before changing configuration

| Symptom | First checks and controlled remedy |
| --- | --- |
| Model fails to load or memory exhaustion | Inspect free RAM/VRAM, loaded models and logs; retry with a smaller model or lower context on an isolated instance. |
| Loads but generation is slow | Check PROCESSOR, GPU support, CPU offloading and whether other workloads share the device. Separate load time from decode time. |
| Small prompts work but long documents fail | Inspect actual context and token budget; shorten history or retrieved chunks first. Increase context only after measuring headroom. |
| One request works, multiple requests fail | Test sequentially; examine parallel-request and loaded-model limits. |
| Memory remains occupied after response | Inspect keep_alive and loaded models. Unload only your test model when idle. |
| Requested context differs from actual | Check version, model-supported maximum and runtime options; record the actual result. |

For local-only operation use a local model and, where required, disable cloud features using the documented settings. Do not expose the unauthenticated local API to untrusted networks. Never place confidential prompts in test logs. Use the official troubleshooting guide for server logs: Windows stores app logs under LOCALAPPDATA/Ollama, macOS has an Ollama log directory, and Linux systemd installations use journalctl. Redact secrets and personal paths before sharing.

Flash Attention and quantized KV caches can reduce memory in supported configurations. Treat them as a second controlled experiment, not the first fix. Their support and quality impact depend on the backend, model and task; do not assume weight quantization and cache quantization are the same setting.

## 6. Practical decision checklist

Choose the smallest model and context that pass your task-specific quality checks. Reserve operating-system and runtime headroom; distinguish RAM from VRAM and measure peak usage. Change one variable at a time. If a larger context is only compensating for unnecessary input, improve retrieval or summarization instead. Never claim a model fits a specific device without evidence from that device or a clearly comparable configuration.

For designing the surrounding workflow, see [from AI prototype to usable product](/insights/from-ai-prototype-to-usable-product/), [validated n8n workflow](/insights/n8n-ai-workflow-webhook-validated-output/) and [practical data validation](/insights/practical-data-validation-ai-ready-pipelines/).

## FAQ

**Is a 4 GB model guaranteed to fit in 4 GB VRAM?** No. Runtime allocations and competing processes must fit too; partial CPU offloading may occur.

**Does reducing context reduce the downloaded file?** No. It changes the runtime token budget, not the stored weights.

**Does a larger context always improve answer quality?** No. Relevant context, the model's supported window and the task's evaluation matter.

**Can I determine peak VRAM from ollama ps alone?** No. It shows the current loaded-model state, not a sampled device-wide peak.

Related practical guides: [RAG for Business Rules in n8n: Retrieval, Chunking and Evaluation](/insights/rag-business-rules-n8n/).
