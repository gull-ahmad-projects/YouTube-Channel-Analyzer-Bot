# 🤖 YouTube Channel Analyzer Bot

A powerful Python automation bot that extracts YouTube video performance metrics and generates a professional weekly report — eliminating manual analytics work.

---

## 📌 Problem Statement

Content creators, digital marketing agencies, and clients often require weekly performance reports of YouTube channels.

Manually:
- Opening each video
- Recording views, likes, comments
- Calculating engagement rate

…is repetitive, time-consuming, and prone to errors.

---

## 💡 Solution

This bot automates the entire workflow without requiring the YouTube API:

- Scrapes structured video data (Title, URL, Views, Likes, Comments)
- Filters videos uploaded in the last 7 days
- Calculates Engagement Rate automatically
- Generates a clean CSV report
- Sends a professional HTML email with the report attached

---

## ⚙️ Tech Stack

- 🐍 Python (Core Logic)
- 🕷️ yt-dlp (YouTube data extraction)
- 📊 Pandas (Data processing & CSV export)
- 📧 smtplib (Email automation)

---

## 🔥 Key Features

- ✅ **Zero API Cost** – No YouTube Data API required
- ✅ **Smart Date Filtering** – Fetch only last 7 days data
- ✅ **Engagement Analytics**  
  `(Likes + Comments) / Views * 100`
- ✅ **Automated Email Reports** – Sends HTML email with CSV attachment
- ✅ **Clean Logging** – Minimal terminal noise
- ✅ **Excel-Friendly CSV** – UTF-8-SIG encoding support

---