const PORT = Number(process.env.PORT || 3000);

module.exports = {
  port: PORT,
  dbStorage: process.env.DB_STORAGE || ":memory:",
  paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || "",
  smtpUser: process.env.SMTP_USER || "",
};
