// Cada marca ocupa una pista fija. La pista cero sigue reservada al estudio original.
export function channelSlot(lane, slot) {
  return 3 * lane + (lane + slot) % 3;
}

export function clipPath(day, lane, slot) {
  return 'retos/' + day + '/' + lane + '-' + (slot + 1) + '.mp4';
}

export const TOPICS = {
  clavalo: { name: 'Clávalo', title: 'Pausa y encaja', text: '¿Lo clavaste a la primera? Cuéntalo en comentarios. #PausaYEncaja #RetoVisual' },
  ojo: { name: 'Tu Ojo Miente', title: 'Ilusión óptica', text: '¿Te han engañado los ojos? Mira el final y cuéntame qué has visto. #IlusiónÓptica' },
  quiz: { name: '¿Te La Sabes Ya?', title: 'Cultura general', text: 'Elige A, B o C antes de ver la respuesta. ¿Has acertado? #CulturaGeneral #Quiz' },
  ciencia: { name: 'Ciencia Inquieta', title: 'Curiosidad científica', text: '¿Qué fenómeno te gustaría que explicáramos después? #Ciencia #Curiosidades' },
};

export function mediaLane(brand) {
  return brand.topic && brand.topic !== 'clavalo' ? brand.topic : brand.lane;
}
