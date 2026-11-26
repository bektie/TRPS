import {test,expect} from 'vitest'; import {validate} from '../src/client.js';
test('valid report',()=>expect(validate('ReportOutput',{date:'2026-01-01',entries:1,exits:0,denied:0}).entries).toBe(1));
test('missing required field is rejected',()=>expect(()=>validate('ReportOutput',{date:'2026-01-01',entries:1,exit:0,denied:0})).toThrow());
