# Prompt 01: <Constraints>

**Task:** Text Summarization

## Weak prompt (before)
```
Explain the Transformer architecture in deep learning by taking me on a journey through how an AI understands and processes a sentence. Start with a simple sentence and show how it is broken into tokens, converted into embeddings, and processed using positional encoding and multi-head self-attention. Explain how each component contributes to understanding relationships between words. Also explain why Transformers are faster to train than traditional recurrent neural networks (RNNs), how causal masking works, and how this architecture became the foundation of modern large language models such as GPT. Use relatable analogies, simple examples, and clear step-by-step explanations. Avoid overly complicated mathematical language while maintaining technical accuracy. End with a real-world application and a short knowledge check.
```

## Improved prompt (after)
```
Summarize the text below
- Transformers help AI understand text, images, and audio by breaking information into smaller parts.
- They look at how different parts relate to each other and understand their order.
- They are faster to train than older systems and are widely used in modern AI tools like GPT.

CONSTRAINTS:
-MAX 60 words
-Exactly 3 Bullet points
-No technical words
-Do not add any new words that are not in the context


```

## Scores (1 to 5)
| Tool | Version | Relevance | Format | Tone | Accuracy |
|------|---------|-----------|--------|------|----------|
| ChatGPT | before | 5 | 4 | 3 | 4 |
| ChatGPT | after | 5 | 5 | 5 | 5 |
| Gemini | before |  |  |  |  |
| Gemini | after |  |  |  |  |
| Claude | before |  |  |  |  |
| Claude | after |  |  |  |  |
| Copilot | before |  |  |  |  |
| Copilot | after |  |  |  |  |

## Failure observed
 The initial explanation was informative but included too much detail, multiple images, and an interactive quiz, which may have made the answer longer than necessary.
## Change made
The explanation was reorganized into simple sections with definitions, requirements, steps, a chemical equation, importance, and a knowledge test.
## Result after change
Improved

## Honest conclusion
The revised explanation was more structured and student-friendly. However, it could still be shortened for someone who needs only a basic school-level explanation.
