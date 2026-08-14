const mongoose = require('mongoose');

const inventorySchema = new mongoose.Schema({
  ingredientName: { type: String, required: true },
  quantity: { type: Number, required: true },
  unit: { type: String, required: true },
  minimumThreshold: { type: Number, default: 10 }
});
const Inventory = mongoose.model('Inventory', inventorySchema);

const menuItemSchema = new mongoose.Schema({
  name: { type: String, required: true },
  price: { type: Number, required: true },
  category: { type: String },
  isAvailable: { type: Boolean, default: true },
  recipe: [{
    ingredient: { type: mongoose.Schema.Types.ObjectId, ref: 'Inventory' },
    quantityRequired: Number
  }]
});
const MenuItem = mongoose.model('MenuItem', menuItemSchema);

const tableSchema = new mongoose.Schema({
  tableNumber: { type: Number, required: true, unique: true },
  capacity: { type: Number, required: true },
  isOccupied: { type: Boolean, default: false }
});
const Table = mongoose.model('Table', tableSchema);

const reservationSchema = new mongoose.Schema({
  tableId: { type: mongoose.Schema.Types.ObjectId, ref: 'Table' },
  customerName: { type: String, required: true },
  date: { type: Date, required: true },
  time: { type: String, required: true },
  status: { type: String, enum: ['Pending', 'Confirmed', 'Cancelled'], default: 'Pending' }
});
const Reservation = mongoose.model('Reservation', reservationSchema);

const orderSchema = new mongoose.Schema({
  tableId: { type: mongoose.Schema.Types.ObjectId, ref: 'Table' },
  items: [{
    menuItem: { type: mongoose.Schema.Types.ObjectId, ref: 'MenuItem' },
    quantity: { type: Number, required: true }
  }],
  totalAmount: { type: Number, required: true },
  status: { type: String, enum: ['Preparing', 'Served', 'Paid'], default: 'Preparing' },
  createdAt: { type: Date, default: Date.now }
});
const Order = mongoose.model('Order', orderSchema);

module.exports = { Inventory, MenuItem, Table, Reservation, Order };