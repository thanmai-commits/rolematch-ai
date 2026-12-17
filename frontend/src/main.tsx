import { createRoot } from "react-dom/client";
import { profile } from "@profile";
import { App } from "./App";
import "./style.css";
createRoot(document.getElementById("root")!).render(<App profile={profile} />);
