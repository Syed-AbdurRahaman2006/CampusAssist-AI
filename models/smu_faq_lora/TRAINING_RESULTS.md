# SMU FAQ LoRA Training Results

## Configuration
- Base model: microsoft/DialoGPT-small
- Dataset: SMU University FAQ (250 records total)
- Training examples: 200
- Validation examples: 50
- Max sequence length: 256
- Batch size: 1
- Gradient accumulation: 8
- Effective batch size: 8
- Epochs: 3
- Learning rate: 0.0002

## LoRA Configuration
- Rank (r): 8
- Alpha: 16
- Dropout: 0.1
- Target modules: c_attn
- Trainable parameters: 294,912 (0.24% of total)

## Training Results
- Device: cuda
- Total training time: 15.3 minutes
- Best validation loss: 5.7830

## Training History

### Epoch 1
- Train Loss: 9.4046
- Val Loss: 7.4067
- Time: 4.8 minutes

### Epoch 2
- Train Loss: 8.3045
- Val Loss: 6.8715
- Time: 5.3 minutes

### Epoch 3
- Train Loss: 7.2142
- Val Loss: 5.7830
- Time: 5.2 minutes

## Model Location
models/smu_faq_lora/best_checkpoint

## Training Date
2026-11-27 11:49:59

## Dataset Source
- Source: https://huggingface.co/datasets/tootooba/SMU_FAQDataset
- Institution: Saint Mary's University, Halifax, Nova Scotia, Canada
- License: MIT License

## Important Notice
This model was fine-tuned on Saint Mary's University (Canada) FAQ data. The answers are specific to that institution and should NOT be presented as verified information about our institution. All responses must include appropriate disclaimers.
