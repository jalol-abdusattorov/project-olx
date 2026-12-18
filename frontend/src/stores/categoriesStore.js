import api from '../api/axios.js'
import { defineStore } from 'pinia';
import { ref, computed } from 'vue';


export const useCategoriesStore = defineStore("useCategoriesStore", () => {
    const loading = ref(false)
    const error = ref(null)

    async function getAllCategories() {
        loading.value = true
        error.value = null

        try {
            const response = await api.get("/categories")
            const data = response.data

            return data
        } catch (exc) {
            const detail = exc.response?.data?.detail;

            if (Array.isArray(detail)) {
                error.value = detail.map(err => err.msg).join("\n");
            } else if (typeof detail === "string") {
                error.value = detail;
            } else {
                error.value = "Something went wrong.";
            }

            throw exc;
        } finally {
            loading.value = false
        }
    }
    async function getAbsolutelyAllCategories() {
        loading.value = true
        error.value = null

        try {
            const response = await api.get("/all-categories")
            const data = response.data

            return data
        } catch (exc) {
            const detail = exc.response?.data?.detail;

            if (Array.isArray(detail)) {
                error.value = detail.map(err => err.msg).join("\n");
            } else if (typeof detail === "string") {
                error.value = detail;
            } else {
                error.value = "Something went wrong.";
            }

            throw exc;
        } finally {
            loading.value = false
        }
    }

    async function getAllGlobalCategories() {
        loading.value = true
        error.value = null

        try {
            const response = await api.get("/categories/only_global")
            const data = response.data

            return data
        } catch (exc) {
            const detail = exc.response?.data?.detail;

            if (Array.isArray(detail)) {
                error.value = detail.map(err => err.msg).join("\n");
            } else if (typeof detail === "string") {
                error.value = detail;
            } else {
                error.value = "Something went wrong.";
            }

            throw exc;
        } finally {
            loading.value = false
        }
    }

    async function globalCategoryDetails(globalCategory) {
        loading.value = true
        error.value = null

        try {
            const response = await api.get(`/category/details/${globalCategory}`)
            const data = response.data

            return data
        } catch (exc) {
            const detail = exc.response?.data?.detail;

            if (Array.isArray(detail)) {
                error.value = detail.map(err => err.msg).join("\n");
            } else if (typeof detail === "string") {
                error.value = detail;
            } else {
                error.value = "Something went wrong.";
            }

            throw exc;
        } finally {
            loading.value = false
        }
    }

    return {
        loading,
        error,
        getAllCategories,
        getAbsolutelyAllCategories,
        getAllGlobalCategories,
        globalCategoryDetails,
    }
})
