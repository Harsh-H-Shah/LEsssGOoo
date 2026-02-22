import { createRouter, createWebHistory } from "vue-router";
import HomePage from "./pages/HomePage.vue";
import LandingPage from "./pages/LandingPage.vue";
import LoadingPage from "./pages/LoadingPage.vue";
import BuildingPage from "./pages/BuildingPage.vue";

const routes = [
  {
    path: "/",
    name: "home",
    component: HomePage,
  },
  {
    path: "/app",
    name: "app",
    component: LandingPage,
  },
  {
    path: "/loading",
    name: "loading",
    component: LoadingPage,
  },
  {
    path: "/game",
    name: "game",
    component: LoadingPage,
  },
  {
    path: "/results",
    name: "results",
    component: BuildingPage,
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
