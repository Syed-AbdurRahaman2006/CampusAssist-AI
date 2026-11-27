# SMU FAQ Training Data

## Original Dataset
- **Source**: https://huggingface.co/datasets/tootooba/SMU_FAQDataset
- **Institution**: Saint Mary's University, Halifax, Nova Scotia, Canada
- **License**: MIT License
- **Total records**: 250

## Processed Data
- **Training examples**: 200
- **Validation examples**: 50
- **Split ratio**: 80/20
- **Random seed**: 42

## Data Format
Each example contains:
- `question`: The original FAQ question (may contain multiple questions)
- `answer`: The complete answer from SMU
- `conversation`: Formatted as "User: <question>\nBot: <answer>"

## Important Notes
1. All answers are specific to Saint Mary's University, Canada
2. Answers should NOT be presented as verified information about our institution
3. The fine-tuned model will learn academic FAQ patterns, not facts about our college
4. All generated responses must include appropriate disclaimers

## Statistics
- Average answer length: 439 characters
- Median answer length: 346 characters
- Max answer length: 2838 characters
- Records with multiple questions: 28

## Processing Date
October 16, 2026
