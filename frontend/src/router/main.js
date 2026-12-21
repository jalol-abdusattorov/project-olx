import { createRouter, createWebHistory } from 'vue-router'
import { isTokenExpired, useAuthStore } from '../stores/auth.js'

const router = createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
    routes: [
        {
            path: "/",
            name: "Home",
            component: () => import('../views/Home.vue'),
            meta: { requiresAuth: true }
        },
        {
            path: "/register",
            name: "Register",
            component: () => import('../views/Register.vue'),
            props: true,
            meta: { requiresGuest: true, hideHeader: true }
        },
        {
            path: "/login",
            name: "Login",
            component: () => import('../views/Login.vue'),
            meta: { requiresGuest: true, hideHeader: true }
        },
        {
            path: "/logout",
            name: "Logout",
            component: () => import('../views/Logout.vue'),
            meta: { requiresAuth: true, hideHeader: true }
        },
        {
            path: '/listings',
            name: 'Listings',
            component: () => import('../views/Listings.vue'),
            meta: { requiresAuth: true },
            props: true,
        },
        {
            path: '/create/listing',
            name: 'CreateListing',
            component: () => import('../views/createListing.vue'),
            meta: { requiresAuth: true },
        },
        {
            path: '/listing/:listingId',
            name: 'ListingDetails',
            component: () => import('../views/ListingDetails.vue'),
            meta: { requiresAuth: true },
        },
        {
            path: '/user/listings',
            name: 'UserListings',
            component: () => import('../views/UserListings.vue'),
            meta: { requiresAuth: true },
        },
        {
            path: '/user/profile',
            name: 'UserProfile',
            component: () => import('../views/UserProfile.vue'),
            meta: { requiresAuth: true },
        },
        {
            path: "/:pathMatch(.*)*",
            name: "NotFound",
            component: () => import('../views/NotFound.vue')
        }
    ],
})

router.beforeEach((to, from) => {
    const authStore = useAuthStore()

    if (to.meta.requiresAuth) {
        if (isTokenExpired(authStore.token)) {
            authStore.logout()
            return { name: "Login" }
        }
    }

    if (to.meta.requiresAuth && !authStore.isAuthenticated) {
        return { name: "Login" }
    }

    if (to.meta.requiresGuest && authStore.isAuthenticated) {
        return { name: "Home" }
    }
})


export default router
