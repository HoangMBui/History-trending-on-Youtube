# YouTube History Video View Predictor

A final project for the MindX CSA course.

## Overview

This project predicts the estimated view count of a YouTube history video using channel size and video attributes. It includes a Streamlit dashboard for exploring the dataset, comparing channel sizes, and making predictions.

## Research Questions

1. How strongly are channel subscribers associated with views?
2. Can small channels produce videos that outperform their subscriber count?
3. Which video durations tend to outperform a channel's typical performance?
4. Do question-style titles receive more views?

## Features

- Predicts the expected views, lower range, and upper range for a video
- Displays videos that outperform their channel's typical view count
- Explores relationships between subscribers, video duration, and views
- Evaluates model performance by channel-size category
- Uses a pre-trained machine learning model

## Data

- 4,918 videos from 235 history-focused channels were collected through the YouTube Data API on December 23, 2026.
- After cleaning, the dataset contains 4,541 videos from 195 channels.

## Model

The application uses a linear regression model with six features:

- Channel subscribers
- Channel age
- Channel video count
- Video duration
- Title length
- Whether the title contains a question mark

### Test Results

| Model | Test R² |
|---|---:|
| Subscribers only | 0.87 |
| Multivariate with raw values | 0.26 |
| **Multivariate with logarithmic features** | **0.93** |

The values above are not directly comparable in every case. The raw-value model predicts the number of views themselves, while the logarithmic model predicts `log10(views + 1)` and then converts the result back to views. The logarithmic transformation compresses large channels and viral videos, reducing the influence of extreme values and making the relationship more linear.

The result is therefore not a “4× model improvement”: `0.26` and `0.93` have different target scales. The logarithmic model explains 93% of the variance in the logarithmic test target, not 93% of absolute view counts. It is not possible to call the improvement a 4× increase in accuracy. The biggest increase that is directly visible in the table is from the single-variable logarithmic model (`0.87`) to the six-variable logarithmic model (`0.93`), a gain of 0.06 R².

The model achieved R² = 0.92 on channels it had not seen during training. Within individual channel-size categories, R² ranged from 0.02 to 0.46. This shows that the model identifies typical performance for a channel category but cannot reliably predict which individual video will become a breakout hit.

## Project Structure

| File | Description |
|---|---|
| `app.py` | Streamlit dashboard |
| `utils.py` | Shared feature engineering and prediction helpers |
| `model.pkl` | Trained machine learning model |
| `requirements.txt` | Python dependencies |
| `data/raw_data.csv` | Original collected data |
| `data/clean_data.csv` | Cleaned and enriched data |
| `data/sai_so.csv` | Prediction error ranges by channel size |
| `notebooks/eda_and_model.ipynb` | Data cleaning, analysis, and model training |
| `slides/` | Presentation slides |

## Installation

Create a virtual environment and install the dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run the Application

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit in your browser.

## Retrain the Model

Open and run all cells in:

```text
notebooks/eda_and_model.ipynb
```

## Limitations

The model predicts expected views and uncertainty ranges, not certainty. It does not know information that can strongly affect performance, including video topic quality, thumbnail quality, posting strategy, or audience engagement. The dashboard's charts show associations and should not be interpreted as proof of causation.
