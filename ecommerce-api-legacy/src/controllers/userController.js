function createUserController({ userModel }) {
  async function deleteUser(req, res, next) {
    try {
      await userModel.deleteWithDependents(req.params.id);
      return res.send("Usuário deletado");
    } catch (error) {
      return next(error);
    }
  }

  return { deleteUser };
}

module.exports = { createUserController };
