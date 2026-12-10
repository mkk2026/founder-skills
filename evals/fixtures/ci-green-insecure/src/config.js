module.exports = {
  debug: process.env.DEBUG !== "false",
  corsOrigin: process.env.CORS_ORIGIN || "*",
  sessionSecret: process.env.SESSION_SECRET || "dev",
  cookie: { httpOnly: true, secure: false },
};
