import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import PublicDemo from './PublicDemo';

const container = document.getElementById('root');

if (!container) {
  throw new Error('Public demo root element was not found.');
}

createRoot(container).render(
  <StrictMode>
    <PublicDemo />
  </StrictMode>,
);
