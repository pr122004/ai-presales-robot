import React, { useState } from "react";
import WelcomeForm from "./pages/WelcomeForm.jsx";
import ChatScreen from "./pages/ChatScreen.jsx";

function App() {
  const [user, setUser] = useState(null); // { userId, name, email, phone }

  if (!user) {
    return <WelcomeForm onUserCreated={setUser} />;
  }

  return <ChatScreen user={user} />;
}

export default App;
