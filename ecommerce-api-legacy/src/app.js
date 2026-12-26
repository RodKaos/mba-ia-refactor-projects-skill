const express = require("express");
const { port } = require("./config/settings");
const { createDatabase, initSchema } = require("./database");
const { seedIfEmpty } = require("./models/seed");
const { createUserModel } = require("./models/userModel");
const { createCourseModel } = require("./models/courseModel");
const { createEnrollmentModel } = require("./models/enrollmentModel");
const { createPaymentModel } = require("./models/paymentModel");
const { createAuditLogModel } = require("./models/auditLogModel");
const { createReportModel } = require("./models/reportModel");
const { createCheckoutController } = require("./controllers/checkoutController");
const { createReportController } = require("./controllers/reportController");
const { createUserController } = require("./controllers/userController");
const { createRouter } = require("./views/routes");
const { errorHandler } = require("./middlewares/errorHandler");
const { createCache } = require("./utils/cache");

async function createApp() {
  const db = createDatabase();
  await initSchema(db);
  await seedIfEmpty(db);

  const cache = createCache();
  const userModel = createUserModel(db);
  const courseModel = createCourseModel(db);
  const enrollmentModel = createEnrollmentModel(db);
  const paymentModel = createPaymentModel(db);
  const auditLogModel = createAuditLogModel(db);
  const reportModel = createReportModel(db);

  const checkoutController = createCheckoutController({
    courseModel,
    userModel,
    enrollmentModel,
    paymentModel,
    auditLogModel,
    cache,
  });
  const reportController = createReportController({ reportModel });
  const userController = createUserController({ userModel });

  const app = express();
  app.use(express.json());
  app.use(
    createRouter({
      checkoutController,
      reportController,
      userController,
    })
  );
  app.use(errorHandler);
  return app;
}

async function start() {
  const app = await createApp();
  app.listen(port, () => {
    console.log(`LMS API rodando na porta ${port}`);
  });
}

if (require.main === module) {
  start().catch((error) => {
    console.error(error);
    process.exit(1);
  });
}

module.exports = { createApp };
