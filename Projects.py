import os
import requests
import json
import csv
import webbrowser
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()

class GitHubPortfolioAnalyzer:
    def __init__(self):
        self.base_url = "https://api.github.com/users/"
        self.token = os.getenv("GITHUB_TOKEN", "")
        self.headers = {"Accept": "application/vnd.github.v3+json"}
        if self.token:
            self.headers["Authorization"] = f"Bearer {self.token}"
            
        # Reports save karne ka folder
        self.output_dir = Path.cwd() / "Portfolio_Reports"
        self.output_dir.mkdir(exist_ok=True)

    # 1. Fetch User Profile (No print statements)
    def fetch_profile(self, username: str) -> dict:
        response = requests.get(self.base_url + username, headers=self.headers)
        response.raise_for_status()
        return response.json()

    # 2. Fetch Repositories (No print statements)
    def fetch_repos(self, username: str) -> list:
        repo_url = f"{self.base_url}{username}/repos?per_page=100&sort=updated"
        response = requests.get(repo_url, headers=self.headers)
        response.raise_for_status()
        return response.json()

    # 3 to 8. Analyze Data Pipeline (Silent Processing)
    def analyze_data(self, profile: dict, repos: list) -> dict:
        languages = {}
        total_stars = 0
        latest_activity = "No Activity"
        
        for repo in repos:
            total_stars += repo.get("stargazers_count", 0)
            lang = repo.get("language")
            if lang:
                languages[lang] = languages.get(lang, 0) + 1

        if repos:
            recent_date = repos[0].get("updated_at", "")
            if recent_date:
                dt_obj = datetime.strptime(recent_date, "%Y-%m-%dT%H:%M:%SZ")
                latest_activity = dt_obj.strftime("%d %b %Y, %I:%M %p")

        sorted_repos = sorted(repos, key=lambda x: x.get("stargazers_count", 0), reverse=True)
        top_projects = [{"name": r["name"], "stars": r["stargazers_count"], "url": r["html_url"]} for r in sorted_repos[:3]]

        score = (profile.get("followers", 0) * 2) + (total_stars * 5) + profile.get("public_repos", 0)
        if score > 500: grade = "🔥 Elite (A+)"
        elif score > 100: grade = "⭐ Professional (A)"
        elif score > 50: grade = "🚀 Rising Star (B)"
        else: grade = "🌱 Beginner (C)"

        return {
            "username": profile.get("login"),
            "name": profile.get("name", "N/A"),
            "avatar_url": profile.get("avatar_url"),
            "followers": profile.get("followers"),
            "total_repos": profile.get("public_repos"),
            "total_stars": total_stars,
            "top_languages": languages,
            "latest_activity": latest_activity,
            "top_projects": top_projects,
            "portfolio_score": score,
            "grade": grade,
            "report_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

    # 9. Generate Reports & Open in Browser
    def generate_reports(self, analysis: dict):
        username = analysis["username"]
        
        # Save JSON (Silent)
        json_path = self.output_dir / f"{username}_report.json"
        with open(json_path, "w" , encoding= "utf-8") as f:
            json.dump(analysis, f, indent=4)
            
        # Save CSV (Silent)
        csv_path = self.output_dir / f"{username}_report.csv"
        with open(csv_path, "w", newline="", encoding= "utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Username", analysis["username"]])
            writer.writerow(["Portfolio Score", analysis["portfolio_score"]])
            writer.writerow(["Grade", analysis["grade"]])
            writer.writerow(["Total Stars", analysis["total_stars"]])
            
        # Generate HTML
        html_path = self.output_dir / f"{username}_dashboard.html"
        html_content = self._create_html_template(analysis)
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html_content)
            
        # 🌐 Directly open in the default web browser
        webbrowser.open(html_path.absolute().as_uri())

    def _create_html_template(self, data: dict) -> str:
        projects_html = ""
        for p in data["top_projects"]:
            projects_html += f"<li><a href='{p['url']}' target='_blank'>{p['name']}</a> ⭐ {p['stars']} Stars</li>"
            
        langs_html = ", ".join([f"{k} ({v})" for k, v in data["top_languages"].items()])

        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>{data['username']} - GitHub Dashboard</title>
            <style>
                body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f0f2f5; margin: 0; padding: 40px; color: #333; }}
                .container {{ max-width: 800px; margin: auto; background: white; padding: 30px; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); }}
                .header {{ display: flex; align-items: center; border-bottom: 2px solid #eee; padding-bottom: 20px; margin-bottom: 20px; }}
                img {{ border-radius: 50%; width: 100px; height: 100px; margin-right: 20px; }}
                .stats {{ display: flex; justify-content: space-between; background: #f8f9fa; padding: 15px; border-radius: 8px; margin-bottom: 20px; }}
                .stat-box {{ text-align: center; }}
                h1, h2, h3 {{ color: #24292e; }}
                .score-card {{ background: linear-gradient(135deg, #6e8efb, #a777e3); color: white; padding: 20px; border-radius: 8px; text-align: center; margin-bottom: 20px; }}
                ul {{ line-height: 1.8; }}
                a {{ color: #0366d6; text-decoration: none; font-weight: bold; }}
                a:hover {{ text-decoration: underline; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <img src="{data['avatar_url']}" alt="Avatar">
                    <div>
                        <h1>{data['name']} (@{data['username']})</h1>
                        <p>Last Active: <b>{data['latest_activity']}</b></p>
                    </div>
                </div>
                
                <div class="score-card">
                    <h2>Developer Grade: {data['grade']}</h2>
                    <p>Total Portfolio Score: <b>{data['portfolio_score']}</b> Points</p>
                </div>

                <div class="stats">
                    <div class="stat-box"><h3>{data['followers']}</h3><p>Followers</p></div>
                    <div class="stat-box"><h3>{data['total_repos']}</h3><p>Repositories</p></div>
                    <div class="stat-box"><h3>{data['total_stars']}</h3><p>Total Stars</p></div>
                </div>

                <h2>🛠️ Top Languages</h2>
                <p>{langs_html if langs_html else "No language data found."}</p>

                <h2>🏆 Top Projects</h2>
                <ul>
                    {projects_html if projects_html else "<li>No public projects found.</li>"}
                </ul>
                
                <p style="text-align: center; color: #777; margin-top: 40px; font-size: 12px;">
                    Generated automatically using Python API Automation • {data['report_time']}
                </p>
            </div>
        </body>
        </html>
        """

    # Error HTML Generator
    def show_error_in_browser(self, error_message: str):
        error_html_path = self.output_dir / "error_dashboard.html"
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Error - GitHub Analyzer</title>
            <style>
                body {{ font-family: sans-serif; background-color: #ffe6e6; padding: 50px; text-align: center; }}
                .error-box {{ background: white; padding: 30px; border-radius: 10px; border: 2px solid #ff4d4d; display: inline-block; }}
                h2 {{ color: #cc0000; }}
            </style>
        </head>
        <body>
            <div class="error-box">
                <h2>❌ System Error Occurred</h2>
                <p><b>Details:</b> {error_message}</p>
                <p>Please check the username or your internet connection.</p>
            </div>
        </body>
        </html>
        """
        with open(error_html_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        
        webbrowser.open(error_html_path.absolute().as_uri())

# Script Execution
if __name__ == "__main__":
    target_username = "waleedcodes" # Yahan kisi ka bhi username likhein
    
    analyzer = GitHubPortfolioAnalyzer()
    
    try:
        # Saara kaam silent (background) mein hoga
        profile_data = analyzer.fetch_profile(target_username)
        repos_data = analyzer.fetch_repos(target_username)
        
        analysis_result = analyzer.analyze_data(profile_data, repos_data)
        analyzer.generate_reports(analysis_result)
        
    except Exception as e:
        # Agar koi error aaye (e.g. 404 User Not Found), toh usay bhi browser mein dikhana
        analyzer.show_error_in_browser(str(e))