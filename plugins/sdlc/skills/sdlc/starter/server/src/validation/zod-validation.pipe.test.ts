import { BadRequestException } from '@nestjs/common';
import { describe, expect, it } from 'vitest';
import { z } from 'zod';
import { ZodValidationPipe } from './zod-validation.pipe.js';

const pipe = new ZodValidationPipe(z.object({ title: z.string().min(1) }));

describe('ZodValidationPipe', () => {
  it('returns the parsed value without unknown fields', () => {
    expect(pipe.transform({ title: 'Broken login', isAdmin: true })).toEqual({
      title: 'Broken login',
    });
  });

  it('rejects invalid input and names the field', () => {
    let thrownError: unknown;
    try {
      pipe.transform({ title: '' });
    } catch (error) {
      thrownError = error;
    }

    expect(thrownError).toBeInstanceOf(BadRequestException);
    expect((thrownError as BadRequestException).getResponse()).toMatchObject({
      message: 'Validation failed',
      issues: [{ field: 'title' }],
    });
  });
});
