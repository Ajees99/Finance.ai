# InvestAI - Intelligent Investment Advisory System

A hackathon-winning, production-quality AI-powered investment advisory platform that provides personalized investment recommendations, smart risk profiling, portfolio optimization, and comprehensive performance projections.

![Version](https://img.shields.io/badge/version-2.0.0-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## 🎯 Features

### Smart Risk Profiling

- Dynamic risk score calculation (0-100) based on age, income, and investment experience
- Three risk categories: Low, Medium, High with visual risk meter
- Personalized asset allocation recommendations based on risk profile

### AI Investment Advisor

- Human-like explanations for portfolio selections
- Diversification insights and recommendations
- Growth potential analysis
- Risk-return matching analysis

### Advanced Portfolio Logic

- Weighted allocation based on expected returns
- Diversification scoring (minimum 3 assets)
- Anti-concentration protection
- Multi-asset support: Stocks, Mutual Funds, Crypto, Gold, Bonds

### Performance Projections

- 1-year, 3-year, 5-year growth calculations
- Compound growth projections
- Monte Carlo simulations (1000 runs)
- Scenario analysis (Conservative, Expected, Optimistic)

### Interactive Charts (Chart.js)

- Pie chart for portfolio allocation
- Line charts for growth projections
- Real-time visualization updates

### Downloadable Reports

- Generate PDF-ready investment reports
- Includes portfolio details, projections, risk metrics
- AI advisor insights

### Compliance

- Required disclaimer: "This is not financial advice. For educational purposes only"
- SEC Reg BI, FINRA 2111 compliance checks

## 🚀 Quick Start

```bash
# Install dependencies
npm install

# Start the server
npm start
```

Open http://localhost:3000 in your browser.

## 📊 API Endpoints

### Smart Risk Profiling

```http
POST /api/risk/profile
Body: { age, monthlyIncome, experience }
Response: { riskScore, category, categoryColor, description, recommendedMix }
```

### Portfolio Recommendation

```http
POST /api/portfolio/recommend
Body: { age, monthlyIncome, experience, investmentAmount, includeCrypto }
Response: { portfolio, riskProfile, projections, expectedReturn, expectedVolatility }
```

### Available Assets

```http
GET /api/assets?type=Stock&riskLevel=medium
Response: { assets: [...], categories: {...} }
```

### Performance Projections

```http
POST /api/projections
Body: { initialValue, expectedReturn, volatility, years }
Response: { year1, year3, year5, monteCarlo, annualizedReturn }
```

### Generate Report

```http
POST /api/report/generate
Body: { userProfile, portfolio, projections, riskProfile }
Response: { report, filename }
```

### Health Check

```http
GET /api/health
```

## 🏗️ Architecture

```
InvestAI/
├── server.js              # Express server entry point
├── package.json            # Dependencies (Express, etc.)
├── config/
│   └── settings.js         # Server configuration
├── routes/
│   └── api.js             # All API endpoints (v2.0)
├── modules/                # Financial analysis modules
│   ├── marketAnalysis.js
│   ├── economicIndicators.js
│   ├── companyAnalysis.js
│   ├── riskAssessment.js
│   ├── portfolioOptimizer.js
│   ├── performanceProjector.js
│   └── complianceChecker.js
├── models/
│   ├── User.js
│   └── Portfolio.js
└── public/
    └── index.html         # Modern fintech UI
```

## 💡 Key Features Explained

### Risk Score Calculation

The smart risk profiling algorithm calculates a score from 0-100:

- **Age Factor**: Younger = higher risk capacity
- **Income Factor**: Higher income = more risk capacity
- **Experience Factor**: More experience = better risk understanding

### Portfolio Diversification Score

- Category spread (40%): Number of unique asset categories
- Asset count (30%): Number of different assets
- Weight distribution (30%): Penalty for concentration

### Monte Carlo Simulation

- 1000 random simulations per projection
- Calculates 5th, 25th, 50th, 75th, 95th percentiles
- Provides realistic range of possible outcomes

## 🎨 UI Features

- **Modern Fintech Design**: Dark theme with gradient backgrounds
- **Glassmorphism Cards**: Semi-transparent card effects
- **Smooth Animations**: Fade-in, slide-in, pulse effects
- **Responsive Layout**: Works on mobile, tablet, desktop
- **Loading States**: Spinner overlays during data fetching
- **Toast Notifications**: Feedback for user actions

## 📈 Demo Workflow

1. Enter your profile details (age, income, experience)
2. Set investment amount and crypto preference
3. Click "Analyze Risk Profile"
4. View your personalized risk score and category
5. See recommended asset allocation
6. Explore portfolio holdings with charts
7. Review 5-year performance projections
8. Download your investment report

## 🔒 Disclaimer

⚠️ **Important**: This is not financial advice. For educational purposes only. Past performance does not guarantee future results. Always consult a licensed financial advisor before making investment decisions.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📝 License

MIT License - feel free to use this project for learning and development.

---

Built with ❤️ for fintech innovation
