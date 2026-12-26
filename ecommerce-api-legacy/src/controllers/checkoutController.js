const { hashPassword } = require("../utils/password");

const DEFAULT_PASSWORD = "123456";
const PAID_CARD_PREFIX = "4";

function createCheckoutController({
  courseModel,
  userModel,
  enrollmentModel,
  paymentModel,
  auditLogModel,
  cache,
}) {
  async function checkout(req, res, next) {
    try {
      const username = req.body.usr;
      const email = req.body.eml;
      const password = req.body.pwd;
      const courseId = req.body.c_id;
      const cardNumber = req.body.card;

      if (!username || !email || !courseId || !cardNumber) {
        return res.status(400).send("Bad Request");
      }
      if (!String(email).includes("@")) {
        return res.status(400).send("Bad Request");
      }

      const course = await courseModel.findActiveById(courseId);
      if (!course) {
        return res.status(404).send("Curso não encontrado");
      }

      let user = await userModel.findByEmail(email);
      let userId;
      if (!user) {
        const created = await userModel.create(
          username,
          email,
          hashPassword(password || DEFAULT_PASSWORD)
        );
        userId = created.lastID;
      } else {
        userId = user.id;
      }

      const paymentStatus = String(cardNumber).startsWith(PAID_CARD_PREFIX)
        ? "PAID"
        : "DENIED";
      if (paymentStatus === "DENIED") {
        return res.status(400).send("Pagamento recusado");
      }

      const enrollment = await enrollmentModel.create(userId, courseId);
      await paymentModel.create(enrollment.lastID, course.price, paymentStatus);
      await auditLogModel.create(`Checkout curso ${courseId} por ${userId}`);
      cache.set(`last_checkout_${userId}`, course.title);

      return res.status(200).json({ msg: "Sucesso", enrollment_id: enrollment.lastID });
    } catch (error) {
      return next(error);
    }
  }

  return { checkout };
}

module.exports = { createCheckoutController };
