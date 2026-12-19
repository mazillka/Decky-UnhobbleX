import React from "react";
import { cleanup } from "@testing-library/react";
import { afterEach } from "vitest";

// tsconfig compiles JSX to window.SP_REACT.createElement, which Decky provides at runtime
(window as any).SP_REACT = React;
afterEach(cleanup);
