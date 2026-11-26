import assert from 'node:assert/strict';
import fs from 'node:fs/promises';

export async function readDefaultDrives() {
  const read = async path => JSON.parse(await fs.readFile('dist/' + path, 'utf8'));
  const [process, baseline, chains, catalog] = await Promise.all([
    read('process-data.json'), read('equipment-provenance.json'), read('drive-chains.json'), read('model-variants.json')
  ]);
  const legacy = new Map(chains.items.map(item => [item.id, item]));
  assert.deepEqual(new Set(legacy.keys()), new Set(process.stages.filter(s => !s.defaultModelId).map(s => s.id)));
  return Promise.all(process.stages.map(async stage => {
    if (!stage.defaultModelId) return {stageId:stage.id, item:legacy.get(stage.id),
      file:'dist/assets/models/' + stage.id + '.glb', sha256:baseline.assets[stage.id].sha256};
    const model = catalog.models.find(m => m.id === stage.defaultModelId && m.stageId === stage.id);
    assert(model, stage.id + ' missing default model');
    const detail = await read('assets/variants/' + model.id + '.json');
    assert.equal(detail.drive.id, model.id);
    return {stageId:stage.id, item:detail.drive, file:'dist/assets/variants/' + model.id + '.glb', sha256:model.sha256};
  }));
}
