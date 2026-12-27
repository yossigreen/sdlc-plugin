import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module.js';
import { loadEnvironment } from './config/environment.js';
import { configureApp } from './configure-app.js';

const environment = loadEnvironment(process.env);
const app = await NestFactory.create(AppModule);
configureApp(app);
await app.listen(environment.PORT);
