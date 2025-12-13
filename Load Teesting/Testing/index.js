const express  = require('express')

const app = express()
const PORT = process.env.PORT || 3000


app.use(express.json())

app.get('/', (req, res) => {
    res.send('Hello World')
})

// Test GET API
app.get('/api/test', (req, res) => {
  res.status(200).json({
    success: true,
    message: 'API is working correctly'
  });
});

// Test POST API
app.post('/api/test', (req, res) => {
  const data = req.body;

  res.status(200).json({
    success: true,
    receivedData: data
  });
});

// Start server
app.listen(PORT, () => {
  console.log(`Server running on http://localhost:${PORT}`);
});