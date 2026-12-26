function createCourseModel(db) {
  return {
    findActiveById(courseId) {
      return db.get("SELECT * FROM courses WHERE id = ? AND active = 1", [courseId]);
    },
    findAll() {
      return db.all("SELECT * FROM courses", []);
    },
  };
}

module.exports = { createCourseModel };
