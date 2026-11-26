import {readFileSync,writeFileSync} from 'node:fs'; import yaml from 'js-yaml';
const doc=yaml.load(readFileSync('../docs/api/openapi.yaml','utf8'));
const schemas=JSON.parse(JSON.stringify(doc.components.schemas).replaceAll('#/components/schemas/','#/definitions/'));
writeFileSync('src/schemas.js','// GENERATED; npm run schemas\nexport const schemas='+JSON.stringify(schemas,null,2)+';\n');
