import { batch } from './simulation.mjs';

self.onmessage = ({ data }) => {
    try {
        const result = batch(data.config, data.tuning);
        self.postMessage({ ticket: data.ticket, result });
    } catch {
        self.postMessage({ ticket: data.ticket, error: true });
    }
};
