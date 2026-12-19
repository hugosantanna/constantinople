import { loomGeometry } from '../Engine/loom-texture.mjs';

self.onmessage = async ({ data }) => {
    try {
        if (data.kind === 'pose') {
            const { clothGLB } = await import('../Engine/loom-pose.mjs');
            const result = await clothGLB(data.draft, data.positions, data.size);
            self.postMessage({ result }, [result.buffer]);
        } else if (data.kind === 'export') {
            const { materialPack } = await import('../Engine/loom-export.mjs');
            const result = await materialPack(data.draft, data.size,
                (n, total) => self.postMessage({ n, total }));
            self.postMessage({ result }, [result.buffer]);
        } else {
            const result = loomGeometry(data.draft, data.size);
            const transfer = Object.values(result).filter(ArrayBuffer.isView).map(field => field.buffer);
            self.postMessage({ result }, transfer);
        }
    } catch {
        self.postMessage({ error: true });
    }
};
