import api from "../api/axios.js"
import { defineStore } from "pinia";
import { ref, computed } from "vue";


export const useUsersStore = defineStore("useUsersStore", () => {
    const loading = ref(false)
    const error = ref(null)



    return {
        loading,
        error,
    } 
})