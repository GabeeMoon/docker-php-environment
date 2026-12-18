<?php

declare(strict_types=1);

// Uso local, sem Docker: php bin/healthcheck.php
require __DIR__ . '/../src/healthcheck.php';

$resultado = healthcheck();
echo json_encode($resultado, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT) . PHP_EOL;
exit($resultado['status'] === 'ok' ? 0 : 1);
