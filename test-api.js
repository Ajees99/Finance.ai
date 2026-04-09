// Test script to verify API endpoints
const http = require("http");

const data = JSON.stringify({
  age: 30,
  monthlyIncome: 8000,
  experience: "Intermediate",
  savings: "Medium",
  goal: "Wealth Growth",
  targetAmount: 50000,
  investmentAmount: 10000,
  includeCrypto: true,
});

const options = {
  hostname: "127.0.0.1",
  port: 5000,
  path: "/api/portfolio/recommend",
  method: "POST",
  headers: {
    "Content-Type": "application/json",
    "Content-Length": data.length,
  },
};

const req = http.request(options, (res) => {
  let body = "";
  res.on("data", (chunk) => {
    body += chunk;
  });
  res.on("end", () => {
    console.log("Status:", res.statusCode);
    console.log("Response:", body);
    try {
      const parsed = JSON.parse(body);
      if (parsed.success) {
        console.log("\n✅ API TEST PASSED!");
        console.log(
          "Portfolio created with",
          parsed.data.portfolio.allocations.length,
          "assets",
        );
      } else {
        console.log("\n❌ API TEST FAILED:", parsed.error);
      }
    } catch (e) {
      console.log("\n❌ Failed to parse response");
    }
  });
});

req.on("error", (e) => {
  console.error("❌ Connection error:", e.message);
});

req.write(data);
req.end();
