// React Native (Expo): replace App.js. Use your computer's LAN IP, not localhost.
import { useEffect, useState } from "react";
import { FlatList, SafeAreaView, Text, View } from "react-native";
const API = "http://192.168.1.10:8000/api/forecast/";

export default function App() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => {
    fetch(API).then(r => { if (!r.ok) throw new Error(); return r.json(); })
      .then(setData).catch(() => setError("Could not load prices. Check the server and IP address."));
  }, []);
  if (!data) return <SafeAreaView><Text style={{ padding: 24 }}>{error || "Loading prices…"}</Text></SafeAreaView>;
  return (
    <SafeAreaView style={{ flex: 1 }}>
      <View style={{ padding: 24 }}>
        <Text style={{ fontSize: 24, fontWeight: "bold" }}>Mandi price forecast</Text>
        <Text>Last price: ₹{data.last_price} per quintal ({data.last_date})</Text>
        <FlatList data={data.forecast} keyExtractor={i => i.week} renderItem={({ item }) => (
          <View style={{ flexDirection: "row", justifyContent: "space-between", paddingVertical: 12 }}>
            <Text>{item.week}</Text><Text>₹{item.price}</Text>
          </View>)} />
        <Text>Data: {data.source}. Model: {data.best_model}.</Text>
      </View>
    </SafeAreaView>
  );
}
