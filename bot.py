import os
import smtplib
import datetime
import pandas as pd
import yt_dlp
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication

# ==========================================
# 1. DIRECT CONFIGURATION
# ==========================================
SENDER_EMAIL = ""         # Apna Gmail
SENDER_PASSWORD = ""        # App Password
RECEIVER_EMAIL = ""            # Receiver Email

# ==========================================
# 2. WARNING KO PERMANENTLY KILL KARNE KA HACK
# ==========================================
class SilentLogger:
    """Ye class yt-dlp ki sabhi warnings ko chuppa degi"""
    def debug(self, msg): pass
    def warning(self, msg): pass
    def error(self, msg): pass

# ==========================================
# 3. BOT CLASS
# ==========================================
class YouTubeScraperBot:
    def __init__(self):
        logger = SilentLogger()
        
        # Logger inject kar diya flat_opts mein
        self.flat_opts = {
            'quiet': True, 
            'extract_flat': True, 
            'logger': logger 
        }
        
        # Logger inject kar diya ydl_opts mein
        self.ydl_opts = {
            'quiet': True, 
            'skip_download': True, 
            'extract_flat': False, 
            'logger': logger,
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

    def get_latest_video_links(self, channel_url, limit=15):
        """Sirf 15 sabse naye videos ke links nikalna."""
        print(f"🔍 Fetching top {limit} latest video links...")
        video_urls = []
        
        try:
            with yt_dlp.YoutubeDL(self.flat_opts) as ydl:
                info = ydl.extract_info(channel_url, download=False)
                
                if 'entries' in info:
                    for entry in info['entries']:
                        if not entry or 'url' not in entry:
                            continue
                        video_urls.append(entry['url'])
                        if len(video_urls) >= limit:
                            break
        except Exception as e:
            print(f"❌ Error fetching links: {e}")
            
        print(f"✅ Extracted {len(video_urls)} links. Fetching stats...")
        return video_urls

    def get_video_stats(self, video_url):
        """Data nikalo aur date check karo."""
        try:
            with yt_dlp.YoutubeDL(self.ydl_opts) as ydl:
                info = ydl.extract_info(video_url, download=False)
                
                publish_date_str = info.get('upload_date', '')
                if publish_date_str:
                    publish_date = datetime.datetime.strptime(publish_date_str, '%Y%m%d').date()
                    
                    # WARNING: Mainne 7 ko 30 kar diya hai taaki MrBeast ki video mil jaye test ke liye.
                    # Agar tum daily upload karne wale channel ko check kar rahe ho, toh 30 ko wapas 7 kar do.
                    sixty_days_ago = datetime.datetime.now().date() - datetime.timedelta(days=60)
                    
                    if publish_date < sixty_days_ago:
                        return None
                else:
                    return None
                
                views = info.get('view_count', 0) or 0
                likes = info.get('like_count', 0) or 0
                comments = info.get('comment_count', 0) or 0
                
                engagement_rate = 0.0
                if views > 0:
                    engagement_rate = round(((likes + comments) / views) * 100, 2)
                
                # return {
                #     'Title': info.get('title', 'Unknown Title'),
                #     'URL': video_url,
                #     'Published Date': str(publish_date),
                #     'Views': views,
                #     'Likes': likes,
                #     'Comments': comments,
                #     'Engagement Rate (%)': engagement_rate
                # }
                return {
                    'Title': info.get('title', 'Unknown Title'),
                    'Published Date': str(publish_date),
                    'Views': views,
                    'Likes': likes,
                    'Comments': comments,
                    'Engagement Rate (%)': engagement_rate,
                    'URL': video_url  # <-- URL ko last mein shift kar diya
                }
                
        except Exception as e:
            return None

    def create_csv_report(self, data, filename="Weekly_YouTube_Report.csv"):
        """CSV save karna."""
        print("📝 Creating CSV Report...")
        df = pd.DataFrame(data)
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"💾 Report saved as: {filename}\n")
        return filename

    def send_email_report(self, csv_filename, channel_name):
        """Email bhejna."""
        print("🚀 Composing and sending Email...")
        subject = f"📊 YouTube Report: {channel_name}"
        
        html_body = f"""
        <div style="font-family: Arial, sans-serif; color: #333; max-width: 600px; margin: auto; border: 1px solid #ddd; padding: 20px; border-radius: 10px;">
            <div style="background-color: #ff0000; color: white; padding: 15px; text-align: center; border-radius: 5px 5px 0 0;">
                <h2 style="margin: 0;">YouTube Scraper Bot</h2>
            </div>
            <div style="padding: 20px; background-color: #f9f9f9;">
                <h3>Hello Team,</h3>
                <p>Your automated report for <strong>{channel_name}</strong> is ready.</p>
            </div>
        </div>
        """
        
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = RECEIVER_EMAIL
        msg['Subject'] = subject
        msg.attach(MIMEText(html_body, 'html'))
        
        with open(csv_filename, "rb") as f:
            part = MIMEApplication(f.read(), Name=os.path.basename(csv_filename))
        part['Content-Disposition'] = f'attachment; filename="{os.path.basename(csv_filename)}"'
        msg.attach(part)
        
        try:
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)
            server.quit()
            print("✅ Email sent successfully!\n")
            return True
        except Exception as e:
            print(f"❌ Failed to send email. ERROR: {e}\n")
            return False


# ==========================================
# 4. MAIN EXECUTION
# ==========================================
if __name__ == "__main__":
    TARGET_CHANNEL_URL = "https://www.youtube.com/@MrBeast/videos"
    CHANNEL_NAME = "MrBeast"
    
    try:
        bot = YouTubeScraperBot()
        video_urls = bot.get_latest_video_links(TARGET_CHANNEL_URL, limit=15)
        
        if not video_urls:
            print("🚫 No videos found on channel.")
            exit()
            
        final_data = []
        for url in video_urls:
            video_data = bot.get_video_stats(url)
            if video_data:
                final_data.append(video_data)
                
        if not final_data:
            print("🚫 Checked latest videos, but none were uploaded in the last 30 days.")
            exit()
            
        csv_file = bot.create_csv_report(final_data, f"{CHANNEL_NAME}_Report.csv")
        bot.send_email_report(csv_file, CHANNEL_NAME)
        print("🎉 All Done!")
        
    except Exception as e:
        print(f"⛔ Script crashed: {e}")