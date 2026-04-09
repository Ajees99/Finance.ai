/**
 * Finance.ai - Intelligent Investment Advisory System
 * Main Server Entry Point
 */

const express = require("express");
const path = require("path");
const config = require("./config/settings");
const apiRoutes = require("./routes/api");

// Initialize Express app
const app = express();

// Middleware
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// Disable caching for static assets in dev to avoid stale JS/CSS
app.disable("etag");
app.use((req, res, next) => {
  res.setHeader("Cache-Control", "no-store");
  next();
});
// CORS for development - Allow all origins for cross-origin requests
app.use((req, res, next) => {
  // Allow requests from any origin
  res.header("Access-Control-Allow-Origin", "*");
  // Allow common HTTP methods
  res.header(
    "Access-Control-Allow-Methods",
    "GET, POST, PUT, DELETE, OPTIONS, PATCH",
  );
  // Allow common headers
  res.header(
    "Access-Control-Allow-Headers",
    "Origin, X-Requested-With, Content-Type, Accept, Authorization",
  );
  // Allow credentials (if needed in future)
  res.header("Access-Control-Allow-Credentials", "true");

  // Handle preflight OPTIONS requests
  if (req.method === "OPTIONS") {
    return res.sendStatus(200);
  }
  next();
});

// Serve static files from public directory (no cache in dev)
app.use(
  express.static(path.join(__dirname, "public"), {
    etag: false,
    maxAge: 0,
    cacheControl: false,
  }),
);

// API Routes (mounted at root since routes already have /api prefix)
app.use("/", apiRoutes);

// Root route - serve the web interface
app.get("/", (req, res) => {
  res.sendFile(path.join(__dirname, "public", "index.html"));
});

// 404 handler
app.use((req, res) => {
  res.status(404).json({
    success: false,
    error: "Endpoint not found",
  });
});

// Error handler
app.use((err, req, res, next) => {
  console.error("Error:", err);
  res.status(500).json({
    success: false,
    error: "Internal server error",
    message: err.message,
  });
});

// Start server
const PORT = config.server.port;
const HOST = config.server.host;

app.listen(PORT, HOST, () => {
  console.log("=".repeat(60));
  console.log("Finance.ai - Intelligent Investment Advisory System");
  console.log("=".repeat(60));
  console.log(`Server running at: http://${HOST}:${PORT}`);
  console.log("");
  console.log("Available endpoints:");
  console.log("  POST /api/risk/profile      - Smart risk profiling");
  console.log("  POST /api/portfolio/recommend - Get portfolio recommendation");
  console.log("  POST /api/sip/calculate     - SIP calculator");
  console.log("  POST /api/projections       - Performance projections");
  console.log("  POST /api/chat              - AI chatbot");
  console.log("  GET  /api/assets            - List available assets");
  console.log("  POST /api/report/generate   - Generate investment report");
  console.log("  GET  /api/health            - Health check");
  console.log("");
  console.log(`Environment: ${process.env.NODE_ENV || "development"}`);
  console.log("=".repeat(60));
});

module.exports = app;
