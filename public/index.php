<?php

declare(strict_types=1);

require __DIR__ . '/../src/healthcheck.php';

header('Content-Type: application/json; charset=utf-8');

$resultado = healthcheck();
http_response_code($resultado['status'] === 'ok' ? 200 : 503);

echo json_encode($resultado, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT) . PHP_EOL;
