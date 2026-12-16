
# project link
https://my-ai-portfolio-qbr2jdgsrau7dphgtwzhpj.streamlit.app/
# Social Engagement Studio

A Streamlit application for exploring social post engagement and generating new caption ideas through the Groq API. All engagement calculations, aggregates, best-day/hour selection, and caption-pattern counts are computed locally with pandas; the LLM is used only to draft ideas.

## 1. Problem and dataset source

**Problem:** Social media teams need a quick way to inspect which post types and posting windows are associated with higher engagement, understand patterns in their best captions, and draft fresh ideas in a similar broad style.

**Included dataset:** `data/sample_posts.csv` is a synthetic example created for this project. It is not sourced from a real account and contains no real personal or confidential data. Replace it with an appropriately authorized export for your own analysis.

Required CSV columns:

- `platform`
- `post_type`
- `caption`
- `post_date` (e.g. `2026-10-05`)
- `post_time` (e.g. `14:30` or `2:30 PM`)
- `likes`
- `comments`
- `shares`

The engagement score is calculated as `likes + comments + shares`. The “best” day/hour is the observed group with the highest average engagement in the uploaded dataset, not a causal prediction.

## 2. Run locally

1. Create a virtual environment and install dependencies:

   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate
   # macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and add your own Groq API key as `GROQ_API_KEY=...`. Do not commit `.env`.
3. Start the app:

   ```bash
   streamlit run app.py
   ```

The app can analyze the included sample CSV without an API key. An API key is required only when you click **Generate ideas with Groq**.

## 3. AI workflow and prompts

1. Read and validate the CSV with pandas.
2. Calculate engagement score (`likes + comments + shares`) and aggregate by post type, weekday, and hour.
3. Rank posts by engagement and inspect the top 10 captions.
4. Compute caption length, hashtag count, question use, and frequent hashtags locally.
5. Send only the top 10 rows and the derived pattern summary needed for generation—not the full CSV—to Groq.
6. Validate the returned JSON and required fields before displaying ideas.
7. Display five ideas and allow the user to download the JSON.

Prompt file: `prompts/idea_generation.txt`.

**Model name used:** `llama-3.3-70b-versatile` by default. The model is configurable in the sidebar; availability may change by Groq account. Calls are made only through the Groq API.

Expected output schema:

```json
{
  "ideas": [
    {
      "platform": "Instagram",
      "post_type": "Carousel",
      "caption": "An original caption...",
      "best_time": "Wednesday 18:00"
    }
  ]
}
```

The app's downloadable JSON contains an `ideas` array. Each idea has exactly the required fields: `platform`, `post_type`, `caption`, and `best_time`.

## 4. Security and responsible AI

- `GROQ_API_KEY` is read from `.env` locally or Streamlit Community Cloud **App settings → Secrets** in deployment.
- Never hardcode or commit API keys. `.env` and `.streamlit/secrets.toml` are git-ignored.
- Upload only data you are authorized to process. Do not upload personal, confidential, or sensitive account exports.
- The prompt requests original captions and prohibits copying existing posts word-for-word.
- The prompt discourages sensitive or misleading hashtags, unsupported performance claims, and sensitive targeting. Review generated captions and hashtags before publishing; automated screening cannot guarantee that every term is appropriate.
- The best day/time reflects observed averages and may be affected by sample size, platform, audience, or other confounders. It is not proof that timing caused engagement.
- The app sends only the top 10 rows and computed pattern summary required for idea generation. Captions are truncated to 500 characters before being sent.
- API failures, missing keys, empty responses, malformed JSON, and invalid idea objects are surfaced as UI error messages.

## 5. Deployment — Streamlit Community Cloud

1. Push this repository to GitHub.
2. In Streamlit Community Cloud, create an app from the repository and select `app.py` as the main file.
3. In the app's **Settings → Secrets**, add:

   ```toml
   GROQ_API_KEY = "your-real-key-here"
   ```

   Use your actual key only in the Streamlit Secrets UI, not in GitHub or source files.
4. Deploy and open the live app URL. Upload `data/sample_posts.csv` to verify the full analysis path, then test idea generation with a configured key.
5. Add the deployed URL here after deployment: **Live app:** _Not deployed yet — add the Streamlit Community Cloud URL after publishing._

## 6. Test results and test log

The project author requested implementation only; the app and tests have **not** been run by the assistant. The test plan is recorded in [`test-log.md`](test-log.md). Fill in Pass/Fail and observations after running the test cases locally. Do not report unrun tests as passing.

## 7. Improvement and re-test

**Prompt change made:** The generation prompt explicitly requires original captions and prohibits copying existing captions word-for-word, while also asking the model to follow broad patterns (length, question usage, hashtag density).

**Re-test result:** Not yet tested. Run the relevant cases in `test-log.md`, compare outputs before/after this prompt change if you have a baseline, and honestly record whether originality improved. No improvement claim is made before testing.

## 8. Evaluation Note

Evaluation focuses on engagement calculations, pattern grounding, and JSON idea quality. Counts, totals, averages, filters, and caption statistics are computed with pandas, never by the LLM. The prompt is grounded in the top 10 posts and computed patterns, and the app validates the JSON structure before displaying results.

## 9. Repository contents

- `app.py` — Streamlit interface and data/AI workflow
- `requirements.txt` — dependencies
- `data/sample_posts.csv` — synthetic sample data, including zero-engagement and emoji-only caption edge cases
- `prompts/idea_generation.txt` — complete generation prompt
- `.env.example` — safe environment-variable template, no real secrets
- `test-log.md` — 10+ test cases to execute and record
