function errorHandler(err, _req, res, _next) {
  const status = err.status || 500;
  res.status(status).send(err.publicMessage || "Erro interno");
}

module.exports = { errorHandler };
