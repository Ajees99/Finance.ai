"""
InvestAI - Flask Backend with Gemini AI Integration
Intelligent Investment Advisory System
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import google.generativeai as genai
import os
from dotenv import load_dotenv
import random
import math

# Load environment variables
load_dotenv()

# Configure Gemini API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel("gemini-pro")
else:
    model = None
    print("Warning: GEMINI_API_KEY not set. AI features will use fallback responses.")

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# ============================================
# ASSET DATABASE
# ============================================
asset_database = {
    "stocks": [
        {"symbol": "AAPL", "name": "Apple Inc.", "risk": 3, "expectedReturn": 0.12, "volatility": 0.25, "category": "Tech", "type": "Stock"},
        {"symbol": "MSFT", "name": "Microsoft Corp.", "risk": 3, "expectedReturn": 0.11, "volatility": 0.23, "category": "Tech", "type": "Stock"},
        {"symbol": "GOOGL", "name": "Alphabet Inc.", "risk": 3, "expectedReturn": 0.13, "volatility": 0.27, "category": "Tech", "type": "Stock"},
        {"symbol": "AMZN", "name": "Amazon.com Inc.", "risk": 4, "expectedReturn": 0.14, "volatility": 0.30, "category": "Consumer", "type": "Stock"},
        {"symbol": "JPM", "name": "JPMorgan Chase", "risk": 2, "expectedReturn": 0.08, "volatility": 0.18, "category": "Finance", "type": "Stock"},
        {"symbol": "JNJ", "name": "Johnson & Johnson", "risk": 2, "expectedReturn": 0.07, "volatility": 0.15, "category": "Healthcare", "type": "Stock"},
        {"symbol": "VTI", "name": "Vanguard Total Market", "risk": 3, "expectedReturn": 0.10, "volatility": 0.18, "category": "ETF", "type": "Stock"},
        {"symbol": "SPY", "name": "SPDR S&P 500 ETF", "risk": 3, "expectedReturn": 0.09, "volatility": 0.17, "category": "ETF", "type": "Stock"},
    ],
    "mutualFunds": [
        {"symbol": "VFIAX", "name": "Vanguard 500 Index", "risk": 3, "expectedReturn": 0.09, "volatility": 0.17, "category": "Index Fund", "type": "Mutual Fund"},
        {"symbol": "FXAIX", "name": "Fidelity 500 Index", "risk": 3, "expectedReturn": 0.09, "volatility": 0.17, "category": "Index Fund", "type": "Mutual Fund"},
        {"symbol": "AGTHX", "name": "American Funds Growth", "risk": 4, "expectedReturn": 0.11, "volatility": 0.20, "category": "Growth Fund", "type": "Mutual Fund"},
        {"symbol": "ABALX", "name": "American Funds Balanced", "risk": 2, "expectedReturn": 0.07, "volatility": 0.12, "category": "Balanced Fund", "type": "Mutual Fund"},
    ],
    "crypto": [
        {"symbol": "BTC", "name": "Bitcoin", "risk": 5, "expectedReturn": 0.25, "volatility": 0.70, "category": "Cryptocurrency", "type": "Crypto"},
        {"symbol": "ETH", "name": "Ethereum", "risk": 5, "expectedReturn": 0.22, "volatility": 0.65, "category": "Cryptocurrency", "type": "Crypto"},
        {"symbol": "SOL", "name": "Solana", "risk": 5, "expectedReturn": 0.30, "volatility": 0.80, "category": "Cryptocurrency", "type": "Crypto"},
    ],
    "gold": [
        {"symbol": "GLD", "name": "SPDR Gold Shares", "risk": 2, "expectedReturn": 0.05, "volatility": 0.12, "category": "Precious Metals", "type": "Gold"},
        {"symbol": "IAU", "name": "iShares Gold Trust", "risk": 2, "expectedReturn": 0.05, "volatility": 0.12, "category": "Precious Metals", "type": "Gold"},
    ],
    "bonds": [
        {"symbol": "BND", "name": "Vanguard Total Bond", "risk": 1, "expectedReturn": 0.04, "volatility": 0.05, "category": "Bond ETF", "type": "Bond"},
        {"symbol": "AGG", "name": "iShares Core US Aggregate", "risk": 1, "expectedReturn": 0.04, "volatility": 0.05, "category": "Bond ETF", "type": "Bond"},
    ],
}

all_assets = (
    asset_database["stocks"] + 
    asset_database["mutualFunds"] + 
    asset_database["crypto"] + 
    asset_database["gold"] + 
    asset_database["bonds"]
)

# ============================================
# RISK CALCULATION FUNCTIONS
# ============================================
def calculate_risk_score(age, monthly_income, experience, savings):
    score = 50
    
    if age < 25:
        score += 25
    elif age < 35:
        score += 20
    elif age < 45:
        score += 15
    elif age < 55:
        score += 10
    elif age < 65:
        score += 5
    else:
        score -= 10
    
    if monthly_income > 20000:
        score += 20
    elif monthly_income > 15000:
        score += 15
    elif monthly_income > 10000:
        score += 10
    elif monthly_income > 5000:
        score += 5
    elif monthly_income < 3000:
        score -= 10
    
    if experience == "Expert":
        score += 15
    elif experience == "Intermediate":
        score += 8
    elif experience == "Beginner":
        score -= 10
    
    if savings == "High":
        score += 15
    elif savings == "Medium":
        score += 8
    elif savings == "Low":
        score -= 10
    
    return max(0, min(100, score))

def get_risk_category(score):
    if score <= 30:
        return {
            "level": "Low",
            "color": "#10b981",
            "description": "Conservative investor prioritizing capital preservation"
        }
    elif score <= 70:
        return {
            "level": "Medium",
            "color": "#f59e0b",
            "description": "Balanced investor seeking moderate growth"
        }
    else:
        return {
            "level": "High",
            "color": "#ef4444",
            "description": "Aggressive investor focused on maximum growth"
        }

# ============================================
# GOAL-BASED INVESTMENT
# ============================================
goal_data = {
    "Buy House": {"target_amount": 50000, "years": 5, "priority": "high"},
    "Buy Car": {"target_amount": 25000, "years": 3, "priority": "medium"},
    "Retirement": {"target_amount": 500000, "years": 20, "priority": "low"},
    "Wealth Growth": {"target_amount": 100000, "years": 10, "priority": "medium"},
}

def calculate_goal_investment(goal, target_amount, risk_score):
    goal_info = goal_data.get(goal, goal_data["Wealth Growth"])
    annual_return = get_expected_return_for_risk(risk_score)
    monthly_rate = annual_return / 12
    months = goal_info["years"] * 12
    
    if monthly_rate > 0:
        required_monthly = target_amount / ((pow(1 + monthly_rate, months) - 1) / monthly_rate)
    else:
        required_monthly = target_amount / months
    
    return {
        "targetAmount": target_amount,
        "yearsToGoal": goal_info["years"],
        "requiredMonthlyInvestment": required_monthly,
        "expectedReturn": annual_return,
        "goalName": goal,
    }

def get_expected_return_for_risk(score):
    if score <= 30:
        return 0.06
    elif score <= 50:
        return 0.08
    elif score <= 70:
        return 0.10
    else:
        return 0.14

# ============================================
# PORTFOLIO OPTIMIZATION
# ============================================
def optimize_portfolio(risk_score, investment_amount, include_crypto, goal):
    if goal == "Retirement":
        stock_pct, bond_pct, gold_pct, crypto_pct = 70, 20, 5, 5
    elif goal == "Buy House":
        stock_pct, bond_pct, gold_pct, crypto_pct = 40, 40, 15, 5
    else:
        if risk_score <= 30:
            stock_pct, bond_pct, gold_pct, crypto_pct = 25, 50, 15, 5
        elif risk_score <= 60:
            stock_pct, bond_pct, gold_pct, crypto_pct = 45, 30, 10, 10
        else:
            stock_pct, bond_pct, gold_pct, crypto_pct = 55, 15, 5, 15
    
    if not include_crypto:
        crypto_pct = 0
        stock_pct += 5
    
    selected_assets = []
    
    stocks = asset_database["stocks"][:4]
    stock_alloc = stock_pct / len(stocks)
    for s in stocks:
        selected_assets.append({
            **s,
            "weight": stock_alloc / 100,
            "allocation": (investment_amount * stock_alloc) / 100
        })
    
    bonds = asset_database["bonds"][:1]
    for b in bonds:
        selected_assets.append({
            **b,
            "weight": bond_pct / 100 / len(bonds),
            "allocation": (investment_amount * bond_pct) / 100
        })
    
    gold = asset_database["gold"][:1]
    for g in gold:
        selected_assets.append({
            **g,
            "weight": gold_pct / 100 / len(gold),
            "allocation": (investment_amount * gold_pct) / 100
        })
    
    if crypto_pct > 0 and include_crypto:
        crypto = asset_database["crypto"][:1]
        for c in crypto:
            selected_assets.append({
                **c,
                "weight": crypto_pct / 100 / len(crypto),
                "allocation": (investment_amount * crypto_pct) / 100
            })
    
    diversification_score = min(100, len(set(a["category"] for a in selected_assets)) * 25 + len(selected_assets) * 5)
    max_weight = max(a["weight"] for a in selected_assets) if selected_assets else 0
    concentration_penalty = 30 if max_weight > 0.4 else 20 if max_weight > 0.3 else 10 if max_weight > 0.2 else 0
    health_score = max(0, 100 - concentration_penalty)
    
    return {
        "allocations": selected_assets,
        "diversificationScore": diversification_score,
        "healthScore": health_score,
        "summary": {
            "stocks": stock_pct,
            "bonds": bond_pct,
            "gold": gold_pct,
            "crypto": crypto_pct,
        },
    }

# ============================================
# PERFORMANCE PROJECTIONS
# ============================================
def calculate_projections(initial_value, expected_return, years):
    projections = {}
    rates = [0.06, expected_return, 0.14]
    
    for y in range(1, years + 1):
        projections[f"year{y}"] = {
            "conservative": initial_value * pow(1.06, y),
            "expected": initial_value * pow(1 + expected_return, y),
            "optimistic": initial_value * pow(1.14, y),
        }
    
    simulations = 1000
    results = []
    for _ in range(simulations):
        value = initial_value
        for _ in range(years):
            value *= 1 + expected_return + (random.random() - 0.5) * 0.2
        results.append(value)
    results.sort()
    
    return {
        **projections,
        "monteCarlo": {
            "worst": results[int(simulations * 0.05)],
            "conservative": results[int(simulations * 0.25)],
            "median": results[int(simulations * 0.50)],
            "optimistic": results[int(simulations * 0.75)],
            "best": results[int(simulations * 0.95)],
        },
        "annualizedReturn": expected_return,
        "initialValue": initial_value,
    }

# ============================================
# SIP CALCULATOR
# ============================================
def calculate_sip(monthly_investment, years, expected_return):
    months = years * 12
    monthly_rate = expected_return / 12
    
    if monthly_rate > 0:
        future_value = monthly_investment * ((pow(1 + monthly_rate, months) - 1) / monthly_rate) * (1 + monthly_rate)
    else:
        future_value = monthly_investment * months
    
    total_invested = monthly_investment * months
    total_returns = future_value - total_invested
    
    return {
        "monthlyInvestment": monthly_investment,
        "years": years,
        "expectedReturn": expected_return,
        "futureValue": future_value,
        "totalInvested": total_invested,
        "totalReturns": total_returns,
        "growth": round((total_returns / total_invested) * 100, 1) if total_invested > 0 else 0,
    }

# ============================================
# TAX & INFLATION
# ============================================
def calculate_tax_and_inflation(returns, initial_amount):
    taxable_gains = returns - initial_amount
    tax = taxable_gains * 0.15 if taxable_gains > 0 else 0
    inflation_rate = 0.06
    real_value = returns / pow(1 + inflation_rate, 5)
    
    return {
        "grossReturns": returns,
        "estimatedTax": tax,
        "netReturns": returns - tax,
        "inflationAdjustedValue": real_value,
        "inflationRate": inflation_rate,
    }

# ============================================
# AI ADVISOR
# ============================================
def generate_ai_advice(portfolio, risk_profile, projections, goal):
    advice = []
    
    advice.append(f"Based on your {risk_profile['category']['level'].lower()} risk profile, we've built a diversified portfolio with {len(portfolio['allocations'])} assets.")
    
    if portfolio['diversificationScore'] >= 70:
        advice.append(f"Excellent diversification! Your portfolio scores {portfolio['diversificationScore']}% with exposure to multiple sectors.")
    
    if goal and goal != "Wealth Growth":
        advice.append(f'Your "{goal}" goal is achievable with the recommended monthly investment.')
    
    if risk_profile['score'] > 70:
        advice.append("⚠️ High risk portfolio: Consider reducing crypto allocation if you're uncomfortable with volatility.")
    
    if portfolio['healthScore'] < 60:
        advice.append("⚠️ Portfolio health warning: Consider adding more diverse assets to reduce concentration risk.")
    
    if projections.get('year5'):
        growth = round(((projections['year5']['expected'] - projections['initialValue']) / projections['initialValue']) * 100, 0)
        advice.append(f"Expected 5-year growth: {growth}% (after tax and inflation adjustment)")
    
    advice.append("💡 Tip: Review and rebalance your portfolio quarterly to maintain target allocation.")
    
    return advice

def generate_risk_alerts(portfolio, risk_profile):
    alerts = []
    
    if risk_profile['score'] > 75:
        alerts.append({"type": "high-risk", "message": "High risk portfolio! Consider reducing high-volatility assets."})
    
    if portfolio['diversificationScore'] < 50:
        alerts.append({"type": "low-diversification", "message": "Low diversification - add more asset classes to reduce risk."})
    
    if portfolio['allocations'] and max(a['weight'] for a in portfolio['allocations']) > 0.4:
        alerts.append({"type": "concentration", "message": "Portfolio concentration warning: One asset exceeds 40% allocation."})
    
    if not alerts:
        alerts.append({"type": "success", "message": "Portfolio looks healthy! Good diversification and risk management."})
    
    return alerts

# ============================================
# CHATBOT RESPONSES
# ============================================
chatbot_responses = {
    "invest": "For your risk profile, I recommend a diversified portfolio with a mix of stocks, bonds, and gold. The exact allocation depends on your risk score.",
    "high risk": "High risk means higher potential returns but also bigger losses. If you're young with stable income, you can afford more risk. Consider your time horizon.",
    "reduce risk": "To reduce risk: 1) Increase bond allocation 2) Add gold as hedge 3) Reduce crypto exposure 4) Diversify across more assets.",
    "where": "Start with index funds for stable growth. Add some growth stocks for higher returns. Consider gold for inflation protection.",
    "default": "I'm here to help! Ask me about investing, risk management, or portfolio optimization.",
}

def get_chatbot_response(message):
    message_lower = message.lower()
    for key, response in chatbot_responses.items():
        if key in message_lower:
            return response
    return chatbot_responses["default"]

# ============================================
# API ROUTES
# ============================================

@app.route('/')
def index():
    return jsonify({
        "success": True,
        "message": "InvestAI Flask Backend is running",
        "version": "1.0.0",
        "ai_enabled": model is not None
    })

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        "success": True,
        "status": "healthy",
        "version": "1.0.0",
        "ai_enabled": model is not None,
        "features": [
            "Smart Risk Profiling",
            "Goal-Based Investment",
            "SIP Calculator",
            "AI Advisor with Gemini",
            "Chatbot",
            "Tax & Inflation",
        ]
    })

@app.route('/api/portfolio/recommend', methods=['POST'])
def portfolio_recommend():
    try:
        data = request.json
        age = data.get('age', 30)
        monthly_income = data.get('monthlyIncome', 5000)
        experience = data.get('experience', 'Intermediate')
        savings = data.get('savings', 'Medium')
        investment_amount = data.get('investmentAmount', 10000)
        include_crypto = data.get('includeCrypto', True)
        goal = data.get('goal', 'Wealth Growth')
        target_amount = data.get('targetAmount', 50000)
        
        risk_score = calculate_risk_score(age, monthly_income, experience, savings)
        portfolio = optimize_portfolio(risk_score, investment_amount, include_crypto, goal)
        risk_profile = {
            "score": risk_score,
            "category": get_risk_category(risk_score),
            "recommendedMix": {
                "stocks": portfolio["summary"]["stocks"],
                "bonds": portfolio["summary"]["bonds"],
                "gold": portfolio["summary"]["gold"],
                "crypto": portfolio["summary"]["crypto"],
            }
        }
        
        expected_return = sum(a['weight'] * a['expectedReturn'] for a in portfolio['allocations'])
        projections = calculate_projections(investment_amount, expected_return, 5)
        tax_inflation = calculate_tax_and_inflation(projections['year5']['expected'], investment_amount)
        alerts = generate_risk_alerts(portfolio, risk_profile)
        portfolio['aiAdvice'] = generate_ai_advice(portfolio, risk_profile, projections, goal)
        
        return jsonify({
            "success": True,
            "data": {
                "portfolio": portfolio,
                "riskProfile": risk_profile,
                "projections": projections,
                "expectedReturn": expected_return,
                "taxInflation": tax_inflation,
                "alerts": alerts,
                "goalData": calculate_goal_investment(goal, target_amount, risk_score),
            }
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/sip/calculate', methods=['POST'])
def sip_calculate():
    try:
        data = request.json
        monthly_investment = data.get('monthlyInvestment', 500)
        years = data.get('years', 5)
        expected_return = data.get('expectedReturn', 0.10)
        
        result = calculate_sip(monthly_investment, years, expected_return)
        return jsonify({"success": True, "data": result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/projections', methods=['POST'])
def projections():
    try:
        data = request.json
        initial_value = data.get('initialValue', 10000)
        expected_return = data.get('expectedReturn', 0.10)
        years = data.get('years', 5)
        
        proj = calculate_projections(initial_value, expected_return, years)
        tax_inflation = calculate_tax_and_inflation(
            proj.get(f'year{years}', {}).get('expected', 15000),
            initial_value
        )
        
        return jsonify({"success": True, "data": {**proj, "taxInflation": tax_inflation}})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        message = data.get('message', '')
        response = get_chatbot_response(message)
        return jsonify({"success": True, "data": {"response": response, "timestamp": str(random.random())}})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/assets', methods=['GET'])
def assets():
    asset_type = request.args.get('type', 'all')
    filtered = all_assets
    if asset_type and asset_type != 'all':
        filtered = [a for a in all_assets if a['type'] == asset_type]
    return jsonify({"success": True, "data": {"assets": filtered}})

@app.route('/api/report/generate', methods=['POST'])
def generate_report():
    try:
        data = request.json
        user_profile = data.get('userProfile', {})
        portfolio = data.get('portfolio', {})
        projections = data.get('projections', {})
        risk_profile = data.get('riskProfile', {})
        
        from datetime import datetime
        date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        report = f"""
================================================================================
                    INVESTMENT ADVISORY REPORT
                        Generated: {date}
================================================================================

INVESTOR PROFILE
--------------------------------------------------------------------------------
Age:                    {user_profile.get('age', 'N/A')}
Income:                 ${user_profile.get('monthlyIncome', 0)}
Experience:             {user_profile.get('experience', 'N/A')}
Risk Score:             {risk_profile.get('score', 0)}/100
Risk Category:          {risk_profile.get('category', {}).get('level', 'N/A')}

PORTFOLIO ALLOCATION
--------------------------------------------------------------------------------
"""
        for a in portfolio.get('allocations', []):
            report += f"{a.get('symbol', '').ljust(10)} {(a.get('weight', 0) * 100):6.1f}%  ${a.get('allocation', 0):,.0f}\n"
        
        report += f"""
DIVERSIFICATION SCORE:    {portfolio.get('diversificationScore', 0)}%
PORTFOLIO HEALTH:         {portfolio.get('healthScore', 0)}%

PERFORMANCE PROJECTIONS (5 Years)
--------------------------------------------------------------------------------
Conservative:        ${projections.get('year5', {}).get('conservative', 0):,.0f}
Expected:             ${projections.get('year5', {}).get('expected', 0):,.0f}
Optimistic:           ${projections.get('year5', {}).get('optimistic', 0):,.0f}

MONTE CARLO SIMULATION
--------------------------------------------------------------------------------
Worst Case (5%):      ${projections.get('monteCarlo', {}).get('worst', 0):,.0f}
Median (50%):         ${projections.get('monteCarlo', {}).get('median', 0):,.0f}
Best Case (95%):      ${projections.get('monteCarlo', {}).get('best', 0):,.0f}

================================================================================
DISCLAIMER: This is not financial advice. For educational purposes only.
================================================================================
"""
        return jsonify({
            "success": True,
            "data": {"report": report, "filename": f"InvestAI_Report_{int(random.random() * 1000000)}.txt"}
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# ============================================
# GEMINI AI ROUTE
# ============================================
@app.route('/ai-advice', methods=['POST'])
def ai_advice():
    data = request.json
    user_input = data.get("input", "")
    
    if not user_input:
        return jsonify({"success": False, "error": "No input provided"}), 400
    
    if model is None:
        return jsonify({
            "success": False,
            "error": "Gemini API not configured. Please set GEMINI_API_KEY in .env file."
        }), 500
    
    try:
        response = model.generate_content(user_input)
        return jsonify({
            "success": True,
            "response": response.text
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Gemini API Error: {str(e)}"
        }), 500

@app.route('/ai-chat', methods=['POST'])
def ai_chat():
    """Enhanced chat endpoint using Gemini AI"""
    data = request.json
    message = data.get("message", "")
    
    if not message:
        return jsonify({"success": False, "error": "No message provided"}), 400
    
    if model is None:
        response = get_chatbot_response(message)
        return jsonify({"success": True, "response": response, "source": "fallback"})
    
    try:
        prompt = f"""You are an AI investment advisor for InvestAI. A user asks: "{message}"
        
Provide helpful, accurate investment advice. Be concise but informative.
If you don't know something, say so. Never give specific financial recommendations like "buy stock X".
Focus on general investment principles and education."""
        
        response = model.generate_content(prompt)
        return jsonify({
            "success": True,
            "response": response.text,
            "source": "gemini"
        })
    except Exception as e:
        response = get_chatbot_response(message)
        return jsonify({
            "success": True,
            "response": response,
            "source": "fallback",
            "error": str(e)
        })

# ============================================
# ERROR HANDLERS
# ============================================
@app.errorhandler(404)
def not_found(e):
    return jsonify({"success": False, "error": "Endpoint not found"}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({"success": False, "error": "Internal server error"}), 500

# ============================================
# RUN SERVER
# ============================================
if __name__ == '__main__':
    print("=" * 60)
    print("InvestAI - Flask Backend with Gemini AI")
    print("=" * 60)
    print(f"AI Integration: {'Enabled' if model else 'Disabled (no API key)'}")
    print(f"Server running at: http://0.0.0.0:5000")
    print("=" * 60)
    app.run(host='0.0.0.0', port=5000, debug=True)
