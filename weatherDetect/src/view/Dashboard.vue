<!-- eslint-disable vue/multi-word-component-names -->
<script setup lang="ts">
import '@/assets/index.css'
import { onMounted, ref, computed } from 'vue';

// --- 資料與狀態 ---
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const weatherData1W = ref<any>(null);
const weatherTime = ref<string>(''); // 起始時間字串

// 控制彈窗顯示
const isModalOpen = ref(false);
const selectedTownName = ref('');
const selectedCityName = ref('');
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const selectedTownData = ref<any>(null);

// --- 取得資料 API ---
const getWeatherData = async () => {
    try {
        const response = await fetch('http://127.0.0.1:5000/api/wheather', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({})
        });
        weatherData1W.value = await response.json();

        if (weatherData1W.value && weatherData1W.value['Data']) {
            // 抓取第一筆資料的時間作為基準 (假設所有縣市時間同步)
            // 你的截圖中 Data[0] 似乎已被 shift 移除，需確保這裡邏輯符合後端回傳
            if (weatherData1W.value['Data'].length > 0) {
                 // 若後端有獨立欄位放時間最好，若無則嘗試抓取
                 // 這裡假設這層結構中有 Time，如果被 shift 掉了，請根據實際情況調整
                 if(weatherData1W.value['Time']) {
                     weatherTime.value = weatherData1W.value['Time'];
                 }
            }
            // 這裡保留你原本的邏輯
            if (weatherData1W.value['Data'][0] && weatherData1W.value['Data'][0]['Time']) {
                 weatherData1W.value['Data'].shift(); 
            }
        }
    } catch (error) {
        console.error('Error fetching weather data:', error);
    }
};

// --- 輔助函式 ---
const getKey = (obj: unknown): string => obj ? Object.keys(obj as object)[0] ?? '' : '';
const getValue = (obj: unknown) => obj ? Object.values(obj as object)[0] : null;

const getDurationHours = (startDate: Date, index: number, totalLength: number): number => {
    // 只有「第一筆」和「最後一筆」需要特殊計算，對齊 06/18
    // (或是你希望最後一筆也單純是對齊，通常這樣比較合理)
    if (index === 0 || index === totalLength - 1) {
        const h = startDate.getHours();
        // 如果目前是 0~5 點，則這筆資料只有 (6-h) 小時 (到 06:00)
        // 如果目前是 6~17 點，這筆資料 (18-h) 小時 (如果是第一筆，可能只有6小時；若是中間正常則為12)
        // 但因為你的規則是 "第一筆例外"，所以這裡我們強制讓它對齊下一個切點
        // 氣象局邏輯：06~18 (12hr), 12~18 (6hr), 18~06 (12hr)
        if (h < 6) return 6 - h;       // 到 06:00
        if (h < 18) return 18 - h;     // 到 18:00
        return (24 - h) + 6;           // 到隔天 06:00
    }
    
    // 中間的資料固定 12 小時
    return 12;
};

// --- 時間格式化函式 ---
// 將 ISO 時間字串往後推算 offsetHours 小時，並格式化為 "MM/DD HH:mm"
const formatRangeString = (start: Date, end: Date) => {
    const format = (d: Date) => {
        const m = (d.getMonth() + 1).toString().padStart(2, '0');
        const dd = d.getDate().toString().padStart(2, '0');
        const hh = d.getHours().toString().padStart(2, '0');
        return `${m}/${dd} ${hh}:00`;
    };

    const startStr = format(start);
    const endHour = end.getHours().toString().padStart(2, '0');
    const endMonth = (end.getMonth() + 1).toString().padStart(2, '0');
    const endDay = end.getDate().toString().padStart(2, '0');

    // 如果在同一天，結束時間只顯示小時
    if (start.getDate() === end.getDate()) {
        return `${startStr} - ${endHour}:00`;
    } else {
        // 跨日則顯示日期
        return `${startStr} - ${endMonth}/${endDay} ${endHour}:00`;
    }
};

// --- 互動邏輯 ---

// 點擊縣市
const SelectCity = (cityName: string) => {
    if (!cityName) return;
    console.log('Selected City:', cityName);
};

// 點擊鄉鎮 (開啟彈窗)
const SelectTown = (cityName: string, townName: string, townData: unknown) => {
    selectedCityName.value = cityName;
    selectedTownName.value = townName;
    selectedTownData.value = townData;
    isModalOpen.value = true; // 開啟彈窗
    console.log('Town Data:', townData);
};

// 關閉彈窗
const closeModal = () => {
    isModalOpen.value = false;
    selectedTownData.value = null;
};

const calculateTimeRange = (baseTimeStr: string, index: number, totalLength: number) => {
    let currentTime = new Date(baseTimeStr);

    // 1. 先推算到「目前這筆資料」的 StartTime
    // 我們必須從第 0 筆開始累加，因為每一筆的長度不一樣，無法用乘法直接算
    for (let i = 0; i < index; i++) {
        const hoursToAdd = getDurationHours(currentTime, i, totalLength);
        currentTime = new Date(currentTime.getTime() + (hoursToAdd * 60 * 60 * 1000));
    }

    const startTime = new Date(currentTime);

    // 2. 計算「目前這筆資料」的 Duration (為了算出 EndTime)
    const duration = getDurationHours(startTime, index, totalLength);
    const endTime = new Date(startTime.getTime() + (duration * 60 * 60 * 1000));

    // 3. 格式化顯示字串
    return formatRangeString(startTime, endTime);
};

// --- 計算屬性：將選中鄉鎮的資料整理成表格需要的格式 ---
const townForecastList = computed(() => {
    if (!selectedTownData.value) return [];
    
    const temps = selectedTownData.value['平均溫度'] || [];
    const rains = selectedTownData.value['12小時降雨機率'] || selectedTownData.value['降雨機率'] || [];
    const conditions = selectedTownData.value['天氣現象'] || [];
    const minTemps = selectedTownData.value['最低溫度'] || [];
    const maxTemps = selectedTownData.value['最高溫度'] || [];
    const maxPerceivedTemps = selectedTownData.value['最高體感溫度'] || [];
    const minPerceivedTemps = selectedTownData.value['最低體感溫度'] || [];
    
    const totalLength = temps.length; // 取得總筆數

    return temps.map((temp: string, index: number) => {
        return {
            // 使用新的累加計算函式，傳入 index 與 總長度
            time: calculateTimeRange(weatherTime.value || new Date().toISOString(), index, totalLength),
            temp: temp,
            rain: rains[index] || '-',
            condition: conditions[index] || '-',
            range: `${minTemps[index] || '?'} - ${maxTemps[index] || '?'}°C` + 
                   ` (體感: ${minPerceivedTemps[index] || '?'} - ${maxPerceivedTemps[index] || '?'}°C)`,
        };
    });
});

onMounted(() => {
    getWeatherData();
    // console.log("data:",weatherData1W)
});
</script>

<template>
    <div class="p-4 md:p-2 relative">
        <div class="mb-6">
            <h1 class="text-3xl font-bold text-green-900 mb-2">天氣預報儀表板</h1>
            <p class="text-gray-600">點擊鄉鎮名稱以查看詳細未來天氣預報</p>
        </div>
        <div v-if="weatherData1W && weatherData1W['Data']" class="grid gap-4 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-3">
            
            <div 
                v-for="(cityItem, index) in weatherData1W['Data']" 
                :key="index"
                class="rounded-lg border border-gray-200 overflow-hidden shadow-md transition-all duration-300 hover:shadow-xl bg-white/60 backdrop-blur-md hover:-translate-y-1"
                @click="SelectCity(getKey(cityItem))"
            >
                <div class="px-6 py-4">
                    <div class="flex mb-4 font-bold justify-between items-center border-b pb-2">
                        <div class="text-xl text-green-800">{{ getKey(cityItem) }}</div>
                        <div class="text-sm text-gray-500">{{ weatherTime.split('T')[0] }}</div>
                    </div>

                    <div class="grid  flex flex-wrap gap-2 lg:grid-cols-4 xl:grid-cols-5 md:grid-cols-3 sm:grid-cols-2"> 
                        <button 
                            v-for="(townItem, tIndex) in getValue(cityItem)" 
                            :key="tIndex"
                            class="px-3 py-2 text-sm bg-gray-100 text-gray-700 rounded-full hover:bg-green-500 hover:text-white transition-colors duration-200"
                            @click.stop="SelectTown(getKey(cityItem), getKey(townItem), getValue(townItem))"
                        >
                            {{ getKey(townItem) }}
                        </button>
                    </div>
                </div>
            </div>
        </div>

        <div v-if="isModalOpen" class="fixed inset-0 z-50 flex items-center justify-center p-5" @click.self="closeModal">
            <div class="bg-white rounded-lg shadow-2xl w-full max-w-2xl max-h-[90vh] overflow-hidden flex flex-col animate-fade-in-up max-w-[60vw]">
                
                <div class="p-4 border-b bg-green-50 flex justify-between items-center">
                    <div>
                        <h3 class="text-xl font-bold text-green-900">{{ selectedCityName }} {{ selectedTownName }}</h3>
                        <p class="text-sm text-gray-600">未來天氣預報 (每8小時更新)</p>
                    </div>
                    <button @click="closeModal" class="text-gray-400 hover:text-gray-700 text-2xl font-bold">&times;</button>
                </div>

                <div class="p-4 overflow-y-auto">
                    <div class="overflow-x-auto">
                        <table class="min-w-full text-left text-sm whitespace-nowrap">
                            <thead class="uppercase tracking-wider border-b-2 border-gray-200 bg-gray-50">
                                <tr>
                                    <th scope="col" class="px-4 py-3 text-gray-600 font-bold">時間</th>
                                    <th scope="col" class="px-4 py-3 text-gray-600 font-bold">天氣現象</th>
                                    <th scope="col" class="px-4 py-3 text-gray-600 font-bold">平均溫度</th>
                                    <th scope="col" class="px-4 py-3 text-gray-600 font-bold">降雨機率</th>
                                    <th scope="col" class="px-20 py-3 text-gray-600 font-bold">氣溫範圍</th>
                                </tr>
                            </thead>
                            <tbody class="divide-y divide-gray-100">
                                <tr v-for="(item, idx) in townForecastList" :key="idx" class="hover:bg-green-50 transition-colors">
                                    <td class="px-4 py-3 font-medium text-gray-900">{{ item.time }}</td>
                                    <td class="px-4 py-3 text-gray-700">{{ item.condition }}</td>
                                    <td class="px-4 py-3 font-bold text-green-600">{{ item.temp }}°C</td>
                                    <td class="px-4 py-3">
                                        <span :class="{'text-red-500 font-bold': parseInt(item.rain) > 50, 'text-gray-500': parseInt(item.rain) <= 50}">
                                            {{ item.rain }}%
                                        </span>
                                    </td>
                                    <td class="px-4 py-3 text-gray-500">{{ item.range }}</td>
                                </tr>
                            </tbody>
                        </table>
                    </div>
                </div>

                <div class="p-4 border-t bg-gray-50 text-right">
                    <button @click="closeModal" class="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700 transition">關閉</button>
                </div>
            </div>
        </div>

    </div>
</template>

<style scoped>
/* 簡單的動畫效果 */
@keyframes fade-in-up {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
.animate-fade-in-up {
  animation: fade-in-up 0.3s ease-out;
}
</style>