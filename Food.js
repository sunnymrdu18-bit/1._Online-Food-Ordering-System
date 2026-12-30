import mongoose from 'mongoose';
const foodSchema=new mongoose.Schema({restaurant:{type:mongoose.Schema.Types.ObjectId,ref:'Restaurant',required:true,index:true},name:{type:String,required:true},description:String,category:String,price:{type:Number,required:true,min:1},image:String,isVeg:{type:Boolean,default:true},available:{type:Boolean,default:true},prepMinutes:{type:Number,default:20}},{timestamps:true});
export default mongoose.model('Food',foodSchema);
