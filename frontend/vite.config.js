// Keep API calls on the browser's origin while FastAPI runs on port 8000.
export default {
  esbuild: { jsx: "automatic" },
  server: {
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        rewrite: (path) => path.slice(4),
      },
    },
  },
};
