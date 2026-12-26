function createReportController({ reportModel }) {
  async function financialReport(_req, res, next) {
    try {
      const rows = await reportModel.financialRows();
      const courses = new Map();

      for (const row of rows) {
        if (!courses.has(row.course_id)) {
          courses.set(row.course_id, {
            course: row.course_title,
            revenue: 0,
            students: [],
          });
        }

        if (row.student_name == null && row.payment_amount == null) {
          continue;
        }

        const courseData = courses.get(row.course_id);
        if (row.payment_status === "PAID") {
          courseData.revenue += row.payment_amount;
        }
        courseData.students.push({
          student: row.student_name || "Unknown",
          paid: row.payment_amount || 0,
        });
      }

      return res.json(Array.from(courses.values()));
    } catch (error) {
      return next(error);
    }
  }

  return { financialReport };
}

module.exports = { createReportController };
