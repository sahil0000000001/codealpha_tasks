const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');
require('dotenv').config();

const { Inventory, MenuItem, Table, Reservation, Order } = require('./models');

const app = express();
app.use(express.json());
app.use(cors());

// Connect to MongoDB
const MONGO_URI = process.env.MONGO_URI || 'mongodb://127.0.0.1:27017/restaurantDB';
mongoose.connect(MONGO_URI)
  .then(() => console.log("MongoDB Connected"))
  .catch(err => console.error(err));

// --- 1. MENU API ---
app.get('/api/menu', async (req, res) => {
  try {
    const menu = await MenuItem.find({ isAvailable: true });
    res.json(menu);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// --- 2. RESERVATIONS API ---
app.post('/api/reservations', async (req, res) => {
  const { customerName, guests, date, time } = req.body;
  try {
    const reservedTables = await Reservation.find({ date, time, status: 'Confirmed' }).select('tableId');
    const reservedTableIds = reservedTables.map(r => r.tableId);

    const availableTable = await Table.findOne({
      _id: { $nin: reservedTableIds },
      capacity: { $gte: guests }
    });

    if (!availableTable) return res.status(400).json({ message: "No tables available." });

    const reservation = new Reservation({ tableId: availableTable._id, customerName, date, time, status: 'Confirmed' });
    await reservation.save();
    res.status(201).json({ message: "Table reserved", reservation });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// --- 3. INVENTORY API ---
app.put('/api/inventory/:id', async (req, res) => {
  try {
    const { addedQuantity } = req.body;
    const inventory = await Inventory.findByIdAndUpdate(req.params.id, { $inc: { quantity: addedQuantity } }, { new: true });
    res.json({ message: "Inventory updated", inventory });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// --- 4. ORDER API ---
app.post('/api/orders', async (req, res) => {
  const { tableId, items } = req.body;
  const session = await mongoose.startSession();
  session.startTransaction();

  try {
    let totalAmount = 0;
    for (const item of items) {
      const menuDoc = await MenuItem.findById(item.menuItem).populate('recipe.ingredient').session(session);
      if (!menuDoc) throw new Error(`Menu item not found`);
      
      totalAmount += (menuDoc.price * item.quantity);

      for (const recipeItem of menuDoc.recipe) {
        const totalDeduction = recipeItem.quantityRequired * item.quantity;
        const inventoryItem = await Inventory.findById(recipeItem.ingredient._id).session(session);
        
        if (inventoryItem.quantity < totalDeduction) throw new Error(`Insufficient inventory: ${inventoryItem.ingredientName}`);
        
        inventoryItem.quantity -= totalDeduction;
        await inventoryItem.save({ session });
      }
    }

    await Table.findByIdAndUpdate(tableId, { isOccupied: true }).session(session);
    const newOrder = new Order({ tableId, items, totalAmount });
    await newOrder.save({ session });

    await session.commitTransaction();
    session.endSession();
    res.status(201).json({ message: "Order placed", order: newOrder });
  } catch (err) {
    await session.abortTransaction();
    session.endSession();
    res.status(400).json({ error: err.message });
  }
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => console.log(`Server running on port ${PORT}`));