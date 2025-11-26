import React, { useState, useEffect } from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import { Bar } from 'react-chartjs-2';
import apiClient from './api'; // We use your existing apiClient

// Register ChartJS components
ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
);

const EnergyChart = ({ deviceId }) => {
  // Default to today's date (YYYY-MM-DD)
  const [selectedDate, setSelectedDate] = useState(new Date().toISOString().split('T')[0]);
  const [chartData, setChartData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (deviceId && selectedDate) {
      fetchData();
    }
  }, [deviceId, selectedDate]);

  const fetchData = async () => {
    setLoading(true);
    setError('');
    try {
      // Call the Monitoring Service Endpoint
      const response = await apiClient.get(`/api/monitoring/consumption/${deviceId}/${selectedDate}`);
      const data = response.data;

      // Transform API data: [{hour: 0, total_consumption: 0.5}, ...] -> Chart Arrays
      const hours = data.map(item => `${item.hour}:00`);
      const values = data.map(item => item.total_consumption);

      setChartData({
        labels: hours,
        datasets: [
          {
            label: 'Energy Consumption (kWh)',
            data: values,
            backgroundColor: 'rgba(53, 162, 235, 0.6)',
            borderColor: 'rgb(53, 162, 235)',
            borderWidth: 1,
          },
        ],
      });
    } catch (err) {
      console.error(err);
      setError('Nu s-au putut încărca datele pentru această dată.');
      setChartData(null);
    } finally {
      setLoading(false);
    }
  };

  const options = {
    responsive: true,
    plugins: {
      legend: { position: 'top' },
      title: { display: true, text: `Consum Orar pe ${selectedDate}` },
    },
    scales: {
      y: {
        beginAtZero: true,
        title: { display: true, text: 'kWh' }
      }
    }
  };

  return (
    <div style={{ marginTop: '15px', padding: '15px', border: '1px solid #eee', borderRadius: '8px', backgroundColor: '#f9f9f9' }}>
      
      <div style={{ marginBottom: '15px', display: 'flex', alignItems: 'center', gap: '10px' }}>
        <label><strong>Selectează Data:</strong></label>
        <input 
          type="date" 
          value={selectedDate} 
          onChange={(e) => setSelectedDate(e.target.value)}
          style={{ padding: '5px' }}
        />
      </div>

      {loading && <p>Se încarcă graficul...</p>}
      {error && <p style={{ color: 'red' }}>{error}</p>}
      
      {!loading && chartData && (
        <Bar options={options} data={chartData} />
      )}
      
      {!loading && !error && !chartData && <p>Nu există date.</p>}
    </div>
  );
};

export default EnergyChart;